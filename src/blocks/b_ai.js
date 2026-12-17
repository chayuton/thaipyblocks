/* ThaiPyBlocks (version 3.11): ready-made AI models — load an image AI model or an LLM from Hugging Face with
   pipeline(), load a picture, classify it, sort it into labels of your own (zero-shot), find the objects in it and
   draw their boxes, and ask an LLM a question.
   Python: the blocks write the code of the transformers library (pipeline, load_image) that runs in Colab or
   Jupyter; the helpers detect_objects, show_image and ask_llm are written into the program like decompose.
   Browser: the same pipelines run with Transformers.js, loaded from the CDN by the first AI block of a run, on the
   ONNX copy of each model. The model files are downloaded from Hugging Face once and kept in the browser's cache;
   a model loaded once stays in memory until the page is closed, so running the program again is quick.
   Loading and running a model takes time, so these blocks yield {wait} to the run loop of src/ui/app_core.js,
   which awaits the job (the stop button ends the wait). Quiet runs (the value pickers) do not run AI blocks. */
(function () {
  const BK = PB.blocks, def = BK.def, Py = PB.py, T = BK.T;
  const PD = 'import pandas as pd', PLT = 'import matplotlib.pyplot as plt';
  const AI = (PB.ai = PB.ai || {});

  /* ---------------- the models ----------------
     id = the Hugging Face model in the Python code · web = its ONNX copy for Transformers.js (same weights)
     mb = download size in the browser (8-bit) · gpu = size of the 4-bit copy used on WebGPU (LLMs) */
  AI.TJS_VERSION = '4.3.2';
  AI.url = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@' + AI.TJS_VERSION;
  const TASKS = {
    'image-classification': { th: TR('จำแนกภาพ'), en: 'image classification', cls: 'ImageClassificationPipeline', mod: 'image_classification' },
    'object-detection': { th: TR('หาวัตถุในภาพ'), en: 'object detection', cls: 'ObjectDetectionPipeline', mod: 'object_detection' },
    'zero-shot-image-classification': { th: TR('จำแนกภาพตามหมวดที่ตั้งเอง'), en: 'zero-shot image classification', cls: 'ZeroShotImageClassificationPipeline', mod: 'zero_shot_image_classification' },
    'text-generation': { th: TR('LLM ตอบคำถาม'), en: 'text generation (LLM)', cls: 'TextGenerationPipeline', mod: 'text_generation' },
  };
  const MODELS = [
    { id: 'google/mobilenet_v2_1.0_224', task: 'image-classification', web: 'onnx-community/mobilenet_v2_1.0_224', mb: 14, dtype: 'fp32', name: 'MobileNetV2', note: TR('เล็กและเร็ว รู้จักของ 1,000 ชนิด') },
    { id: 'google/vit-base-patch16-224', task: 'image-classification', web: 'Xenova/vit-base-patch16-224', mb: 88, name: 'ViT-Base', note: TR('แม่นกว่า รู้จักของ 1,000 ชนิด') },
    { id: 'hustvl/yolos-tiny', task: 'object-detection', web: 'Xenova/yolos-tiny', mb: 10, name: 'YOLOS-tiny', note: TR('เล็กและเร็ว หาวัตถุ 80 ชนิด') },
    { id: 'facebook/detr-resnet-50', task: 'object-detection', web: 'Xenova/detr-resnet-50', mb: 43, name: 'DETR-ResNet-50', note: TR('แม่นกว่า หาวัตถุ 80 ชนิด'), pip: 'timm' },
    { id: 'openai/clip-vit-base-patch32', task: 'zero-shot-image-classification', web: 'Xenova/clip-vit-base-patch32', mb: 154, name: 'CLIP ViT-B/32', note: TR('จัดรูปเข้าหมวดที่ตั้งชื่อเอง (คำภาษาอังกฤษ)') },
    { id: 'HuggingFaceTB/SmolLM2-135M-Instruct', task: 'text-generation', web: 'HuggingFaceTB/SmolLM2-135M-Instruct', mb: 137, gpu: 118, name: 'SmolLM2-135M', note: TR('เล็กและเร็ว ตอบภาษาอังกฤษ') },
    { id: 'Qwen/Qwen2.5-0.5B-Instruct', task: 'text-generation', web: 'onnx-community/Qwen2.5-0.5B-Instruct', mb: 512, gpu: 483, name: 'Qwen2.5-0.5B', note: TR('ตอบภาษาไทยได้') },
    { id: 'Qwen/Qwen3-0.6B', task: 'text-generation', web: 'onnx-community/Qwen3-0.6B-ONNX', mb: 618, gpu: 570, name: 'Qwen3-0.6B', note: TR('ภาษาไทยดีที่สุดในชุดนี้') },
  ];
  /* dtype: the weights used on the CPU (WebAssembly). 8-bit (q8) by default; MobileNetV2 keeps 32-bit weights because its 8-bit copy answers wrongly */
  const MODEL = new Map(MODELS.map((m) => [m.id, m]));
  const modelOf = (id) => MODEL.get(id) || MODELS[0];
  const firstOf = (task) => MODELS.find((m) => m.task === task);
  const sizeText = (m) => (m.gpu ? TR`ประมาณ ${m.mb} MB` : `${m.mb} MB`);
  AI.TASKS = TASKS; AI.MODELS = MODELS; AI.modelOf = modelOf;

  /* ---------------- sample pictures: the Transformers.js documentation images on Hugging Face ---------------- */
  const IMG_BASE = 'https://huggingface.co/datasets/Xenova/transformers.js-docs/resolve/main/';
  const IMAGES = [
    { file: 'tiger.jpg', th: TR('เสือโคร่ง') },
    { file: 'cats.jpg', th: TR('แมว 2 ตัวบนโซฟา') },
    { file: 'corgi.jpg', th: TR('สุนัขคอร์กี') },
    { file: 'butterfly.jpg', th: TR('ผีเสื้อ') },
    { file: 'football-match.jpg', th: TR('การแข่งขันฟุตบอล') },
    { file: 'city-streets.jpg', th: TR('ถนนในเมือง') },
    { file: 'savanna.jpg', th: TR('ทุ่งหญ้าสะวันนา') },
    { file: 'airport.jpg', th: TR('สนามบิน') },
  ].map((x) => Object.assign(x, { url: IMG_BASE + x.file }));
  AI.IMAGES = IMAGES; AI.IMG_BASE = IMG_BASE;
  AI.uploads = AI.uploads || new Map();          /* pictures uploaded in this page: name → { url (blob:), bytes, type } */
  const isUrl = (s) => /^(https?|data|blob):/i.test(String(s || ''));
  /* the name shown on the block: the file name of a link, the name of an upload */
  const shortName = (v) => {
    v = String(v || '');
    if (v.startsWith(IMG_BASE)) return '…/' + v.slice(IMG_BASE.length);
    if (/^https?:/i.test(v)) { const p = v.split('?')[0].split('/').filter(Boolean); return p.length > 2 ? p[1] + '/…/' + p[p.length - 1] : v; }
    return v;
  };
  AI.shortName = shortName;

  /* ---------------- Python values the blocks hand around ---------------- */
  class AIPipeline {
    constructor(model, pipe, info) { this.model = model; this.pipe = pipe; this.device = info.device; this.dtype = info.dtype; }
    pyType() { return TASKS[this.model.task].cls; }
    __repr__() { const t = TASKS[this.model.task]; return `<transformers.pipelines.${t.mod}.${t.cls} object>`; }
  }
  /* a picture as load_image gives it: a PIL image in RGB; the pixels sit on a canvas the models read */
  class AIImage {
    constructor(src, name, canvas) { this.src = src; this.name = name; this.canvas = canvas; this.width = canvas.width; this.height = canvas.height; }
    pyType() { return 'Image'; }
    __repr__() { return `<PIL.Image.Image image mode=RGB size=${this.width}x${this.height}>`; }
  }
  PB.AIPipeline = AIPipeline; PB.AIImage = AIImage;

  /* ---------------- the runtime ---------------- */
  const progress = (text, frac) => { if (PB.onProgress) PB.onProgress(text, frac); };
  const DONE = Symbol('ai-done');
  /* one asynchronous step of an AI block: the run loop of the app awaits job() and sends the result back.
     Other drivers of the interpreter (the quiet runs of the value pickers, tests) do not start the job. */
  const runErr = (e) => (e instanceof PB.PyError ? e : PB.err('RuntimeError', String((e && e.message) || e), TR('โมเดล AI ทำงานไม่สำเร็จ'), TR('กด ▶ รัน อีกครั้ง ถ้ายังไม่ได้ให้เลือกโมเดลที่เล็กกว่า หรือปิดแท็บอื่นแล้วโหลดหน้าใหม่')));
  function* wait(job, text) {
    const r = yield { wait: () => Promise.resolve().then(job).then((value) => ({ [DONE]: true, value }), (e) => { throw runErr(e); }), progress: text };
    if (!r || !r[DONE]) throw PB.err('RuntimeError', 'AI blocks run only when the program is run', TR('บล็อก AI สำเร็จรูปทำงานเมื่อกด ▶ รัน เท่านั้น'), TR('กด ▶ รัน เพื่อโหลดโมเดลและให้โมเดลทำงาน'));
    return r.value;
  }
  AI.wait = wait;

  /* Transformers.js: an ES module from the CDN, imported once per page */
  function transformers() {
    if (!AI.lib) {
      AI.lib = import(AI.url).catch((e) => {
        AI.lib = null;
        throw PB.err('ConnectionError', `Failed to load Transformers.js from ${AI.url} (${(e && e.message) || e})`, TR('โหลดไลบรารี Transformers.js ไม่ได้ บล็อก AI สำเร็จรูปต้องต่ออินเทอร์เน็ต'), TR('ตรวจการเชื่อมต่ออินเทอร์เน็ต แล้วกด ▶ รัน อีกครั้ง'));
      });
    }
    return AI.lib;
  }
  AI.transformers = transformers;
  /* LLMs run on the graphics card (WebGPU, 4-bit weights) when the browser can, otherwise on the CPU (WebAssembly).
     #ai=cpu in the address keeps them on the CPU (for a graphics driver that gives wrong answers) */
  AI.device = AI.device || (typeof location !== 'undefined' && /[#&?]ai=(cpu|wasm)\b/.test((location.hash || '') + '&' + (location.search || '')) ? 'wasm' : 'auto');
  async function gpuF16() {
    if (AI.device === 'wasm') return false;
    try { if (!navigator.gpu) return false; const a = await navigator.gpu.requestAdapter(); return !!(a && a.features && a.features.has('shader-f16')); } catch (e) { return false; }
  }
  const MB = (n) => (n / 1048576).toFixed(n < 10485760 ? 1 : 0);
  function loadErr(m, e) {
    if (e instanceof PB.PyError) return e;
    const msg = String((e && e.message) || e || '');
    if (/memory|allocat|OOM/i.test(msg)) return PB.err('MemoryError', msg, TR`หน่วยความจำไม่พอสำหรับโมเดล ${m.name}`, TR('ปิดแท็บอื่น หรือเลือกโมเดลที่เล็กกว่า'));
    return PB.err('OSError', `Can't load the model '${m.web}': ${msg}`, TR`ดาวน์โหลดโมเดล ${m.name} จาก huggingface.co ไม่ได้`, TR('ตรวจการเชื่อมต่ออินเทอร์เน็ต (เครือข่ายบางแห่งปิด huggingface.co) แล้วกด ▶ รัน อีกครั้ง'));
  }
  AI.pipes = AI.pipes || new Map();              /* model id → Promise<AIPipeline>, kept while the page is open */
  function loadPipeline(m) {
    if (AI.pipes.has(m.id)) return AI.pipes.get(m.id);
    const job = (async () => {
      const T = await transformers();
      /* LLMs are large: at most two stay in memory (enough to compare two); a third closes the one loaded first */
      if (m.task === 'text-generation') {
        const others = Array.from(AI.pipes.keys()).filter((id) => id !== m.id && modelOf(id).task === 'text-generation');
        for (const id of others.slice(0, Math.max(0, others.length - 1))) {
          const p = AI.pipes.get(id); AI.pipes.delete(id);
          p.then((x) => { x.disposed = true; if (x.pipe && x.pipe.dispose) return x.pipe.dispose(); }).catch(() => {});
        }
      }
      const files = new Map();
      /* the MB count shows once 1 MB or more is on its way (the small config files first would read 0.0 / 0.0 MB) */
      const progress_callback = (d) => {
        if (!d) return;
        if (d.status === 'progress_total' && d.total >= 1048576) progress(TR`ดาวน์โหลดโมเดล ${m.name} ${MB(d.loaded)} / ${MB(d.total)} MB`, Math.min(1, d.loaded / d.total));
        else if (d.status === 'progress' && d.total) {
          files.set(d.file, [d.loaded, d.total]);
          let a = 0, t = 0; for (const [l, n] of files.values()) { a += l; t += n; }
          if (t >= 1048576) progress(TR`ดาวน์โหลดโมเดล ${m.name} ${MB(a)} / ${MB(t)} MB`, Math.min(1, a / t));
        } else if (d.status === 'ready') progress(TR`เตรียมโมเดล ${m.name}…`);
      };
      const make = (device, dtype) => T.pipeline(m.task, m.web, { device, dtype, progress_callback }).then((pipe) => new AIPipeline(m, pipe, { device, dtype }));
      if (m.task === 'text-generation' && await gpuF16()) {
        try { return await make('webgpu', 'q4f16'); } catch (e) { console.warn('WebGPU failed, using WebAssembly', e); }
      }
      return await make('wasm', m.dtype || 'q8');
    })();
    const kept = job.catch((e) => { AI.pipes.delete(m.id); throw loadErr(m, e); });
    AI.pipes.set(m.id, kept);
    return kept;
  }
  AI.loadPipeline = loadPipeline;

  /* pictures: decoded once per page; drawn on a canvas with CORS so the models and the PDF can read the pixels */
  AI.pictures = AI.pictures || new Map();
  function picture(src) {
    const up = AI.uploads.get(src);
    const url = up ? up.url : src;
    if (!up && !isUrl(src)) {
      return Promise.reject(PB.err('ValueError', `Incorrect image source. Must be a valid URL starting with \`http://\` or \`https://\`, a valid path to an image file, or a base64 encoded string. Got ${src}.`,
        src ? TR`ไม่พบรูป ${src} ในหน้านี้` : TR('ยังไม่ได้เลือกรูป'), TR('กดช่องรูปเพื่อเลือกรูปตัวอย่าง หรืออัปโหลดรูปอีกครั้ง (รูปที่อัปโหลดอยู่ในเครื่องคุณเท่านั้น ต้องอัปโหลดใหม่ทุกครั้งที่เปิดหน้า)')));
    }
    if (AI.pictures.has(url)) return AI.pictures.get(url);
    const name = up ? src : decodeURIComponent((String(src).split('?')[0].split('/').pop() || 'image').slice(0, 80));
    const p = new Promise((resolve, reject) => {
      const img = new Image();
      img.crossOrigin = 'anonymous';
      img.decoding = 'async';
      img.onload = () => {
        const cv = document.createElement('canvas'); cv.width = img.naturalWidth; cv.height = img.naturalHeight;
        cv.getContext('2d').drawImage(img, 0, 0);
        resolve(new AIImage(src, name, cv));
      };
      img.onerror = () => reject(PB.err('OSError', `cannot identify image file '${name}'`, TR`โหลดรูป ${name} ไม่ได้`, TR('ตรวจลิงก์ของรูป (ต้องเป็นไฟล์รูป .jpg .png .webp) หรือดาวน์โหลดรูปมาแล้วอัปโหลดแทน เพราะบางเว็บไม่ให้หน้าเว็บอื่นอ่านรูป')));
      img.src = url;
    });
    const kept = p.catch((e) => { AI.pictures.delete(url); throw e; });
    AI.pictures.set(url, kept);
    return kept;
  }
  AI.picture = picture;
  /* a picture uploaded from this computer (the picker's upload button) */
  AI.addUpload = async (file) => {
    const bytes = new Uint8Array(await file.arrayBuffer());
    const old = AI.uploads.get(file.name);
    if (old) { AI.pictures.delete(old.url); URL.revokeObjectURL(old.url); }
    const url = URL.createObjectURL(new Blob([bytes], { type: file.type || 'image/jpeg' }));
    AI.uploads.set(file.name, { url, bytes, type: file.type });
    return file.name;
  };

  /* the variables the blocks need, with errors that say what to do */
  function pipeOf(I, b, field, task) {
    const name = I.vname(b, field), v = I.get(name);
    if (!(v instanceof AIPipeline)) throw PB.err('TypeError', `'${PB.typeName(v)}' object is not callable`, TR`ตัวแปร ${name} ไม่ใช่โมเดล AI แต่เป็น ${PB.typeName(v)}`, TR`เก็บโมเดลจากบล็อก "โหลดโมเดล AI" pipeline("${task}", …) ไว้ในตัวแปร ${name} ก่อน`);
    if (v.disposed) throw PB.err('RuntimeError', `the ${v.model.name} pipeline was closed to free memory`, TR`${name} (${v.model.name}) ถูกปิดไปแล้วเพื่อคืนหน่วยความจำ เพราะโหลด LLM ตัวที่ 3 ต่อจากนั้น`, TR('ในเบราว์เซอร์เก็บ LLM ได้ครั้งละ 2 ตัว: โหลดโมเดลนี้ใหม่ก่อนถาม'));
    if (v.model.task !== task) throw PB.err('ValueError', `'${name}' is a "${v.model.task}" pipeline, this block needs a "${task}" pipeline`, TR`${name} เป็นโมเดลสำหรับงาน${TASKS[v.model.task].th} ใช้กับบล็อกนี้ไม่ได้`, TR`บล็อกนี้ใช้โมเดลของงาน "${task}" (${TASKS[task].th})`);
    return v;
  }
  /* a picture variable; for the models a link or the name of an uploaded picture works too, as in Python
     (pipelines open them; plt.imshow in show_image does not) */
  function* imageOf(I, b, field, strict) {
    const name = I.vname(b, field), v = I.get(name);
    if (v instanceof AIImage) return v;
    if (typeof v === 'string' && !strict) return yield* wait(() => picture(v), TR('กำลังโหลดรูป…'));
    throw PB.err('TypeError', `Incorrect format used for image. Should be an url linking to an image, a base64 string, a local path, or a PIL image.`, TR`ตัวแปร ${name} ไม่ใช่รูปภาพ แต่เป็น ${PB.typeName(v)}`, TR`เก็บรูปจากบล็อก "รูปภาพ" load_image(…) ไว้ในตัวแปร ${name} ก่อน`);
  }

  /* ---------------- block fields ---------------- */
  /* the model menu: each model with its task, what it is good at and its size; the block shows the Python string */
  const modelLabel = (m) => `${TASKS[m.task].th} · ${m.name} — ${m.note} (${sizeText(m)})`;
  class FieldAIModel extends Blockly.FieldDropdown {
    constructor(value) {
      super(FieldAIModel.options);
      if (value && MODEL.has(value)) this.setValue(value);
    }
    static fromJson(o) { return new this(o.value); }
    static options() {
      const out = [];
      MODELS.forEach((m, i) => { if (i && m.task !== MODELS[i - 1].task) out.push(Blockly.FieldDropdown.SEPARATOR); out.push([modelLabel(m), m.id]); });
      return out;
    }
    doClassValidation_(v) { return MODEL.has(v) ? v : null; }
    /* the task label of the block follows the model (also while a saved program loads, and in the palette) */
    doValueUpdate_(v) {
      super.doValueUpdate_(v);
      const b = this.getSourceBlock(), t = b && b.getField('TASK'), lit = '"' + modelOf(v).task + '"';
      if (t && t.getValue() !== lit) t.setValue(lit);
    }
    getText_() { const v = this.getValue(); return v ? '"' + v + '"' : null; }
  }
  /* the picture picker: the sample pictures, the pictures uploaded in this page, an upload button and a typed link */
  class FieldPicture extends Blockly.FieldTextInput {
    constructor(value) { super(value || IMAGES[0].url); }
    static fromJson(o) { return new this(o.text); }
    getText_() { const v = this.getValue(); return v ? '"' + shortName(v) + '"' : TR('เลือกรูป…'); }
    showEditor_(e) {
      const items = IMAGES.map((x) => ({ name: x.file, hint: x.th })).concat(Array.from(AI.uploads.keys()).map((n) => ({ name: n, hint: TR('รูปของฉัน') })));
      const cur = this.getValue(), sample = IMAGES.find((x) => x.url === cur);
      BK.buildPicker(this, items, {
        multi: false, current: sample ? sample.file : cur, emptyText: '', title: TR('รูปตัวอย่าง (Hugging Face) และรูปของฉัน'),
        note: TR('รูปจากเว็บอื่น: กด "พิมพ์ลิงก์รูปเอง" แล้ววางลิงก์ที่ลงท้ายด้วย .jpg หรือ .png'),
        onPick: (name) => { const s = IMAGES.find((x) => x.file === name); this.setValue(s ? s.url : name); Blockly.DropDownDiv.hideIfOwner(this); },
        typeOwn: () => super.showEditor_(e),
      });
      const div = Blockly.DropDownDiv.getContentDiv();
      const own = div.querySelector('.pb-picker-link'); if (own) own.textContent = TR('พิมพ์ลิงก์รูปเอง');
      const up = document.createElement('button'); up.type = 'button'; up.className = 'pb-picker-upload'; up.textContent = TR('อัปโหลดรูปของฉัน (.jpg .png .webp)');
      up.addEventListener('click', () => {
        Blockly.DropDownDiv.hideWithoutAnimation();
        const inp = document.createElement('input'); inp.type = 'file'; inp.accept = 'image/*'; inp.style.display = 'none';
        inp.addEventListener('change', async () => {
          const f = inp.files[0]; inp.remove(); if (!f) return;
          try { this.setValue(await AI.addUpload(f)); if (PB.u && PB.u.toast) PB.u.toast(TR`อัปโหลด ${f.name} แล้ว`); } catch (err) { if (PB.u && PB.u.alert) PB.u.alert(TR('อ่านรูปไม่สำเร็จ: ') + err.message); }
        });
        document.body.appendChild(inp); inp.click();
      });
      div.firstChild.prepend(up);
    }
  }
  Blockly.fieldRegistry.register('field_pbaimodel', FieldAIModel);
  Blockly.fieldRegistry.register('field_pbimage', FieldPicture);
  BK.FieldAIModel = FieldAIModel; BK.FieldPicture = FieldPicture;

  /* ---------------- Python helpers written into the program ---------------- */
  const DETECT_PY = TR`def detect_objects(detector, image, threshold=0.9):
    """หาวัตถุในรูป ได้ตาราง 1 แถวต่อ 1 วัตถุ: label (ชนิด) score (ความมั่นใจ 0–1)
    และกรอบ xmin, ymin, xmax, ymax (พิกเซล) เรียงจากมั่นใจมากไปน้อย"""
    found = detector(image, threshold=threshold)
    rows = [{"label": d["label"], "score": d["score"], **d["box"]} for d in found]
    objects = pd.DataFrame(rows, columns=["label", "score", "xmin", "ymin", "xmax", "ymax"])
    return objects.sort_values("score", ascending=False, ignore_index=True)`;
  const SHOW_PY = TR`def show_image(image, objects=None, title=""):
    """แสดงรูปภาพ ถ้าให้ตาราง objects จาก detect_objects มาด้วย จะวาดกรอบและชื่อวัตถุทับบนรูป"""
    plt.figure(figsize=(8, 6))
    plt.imshow(image)
    if objects is not None:
        for _, obj in objects.iterrows():
            x, y = obj["xmin"], obj["ymin"]
            w, h = obj["xmax"] - x, obj["ymax"] - y
            plt.gca().add_patch(plt.Rectangle((x, y), w, h, fill=False, color="red", linewidth=2))
            plt.text(x, y, f"{obj['label']} {obj['score']:.2f}", color="white", backgroundcolor="red", fontsize=9)
    plt.axis("off")
    plt.title(title)
    plt.show()`;
  const ASK_PY = TR`def ask_llm(llm, prompt, system="", max_new_tokens=128):
    """ส่งคำถาม (prompt) ให้ LLM แล้วได้คำตอบเป็นข้อความ
    system = คำสั่งกำกับวิธีตอบ · max_new_tokens = ความยาวคำตอบสูงสุด (นับเป็นโทเคน)
    do_sample=False: เลือกคำที่น่าจะเป็นที่สุดทุกครั้ง ถามซ้ำจึงได้คำตอบเดิม
    no_repeat_ngram_size=8: ห้ามใช้โทเคนเรียงกัน 8 ตัวซ้ำ คำตอบจึงไม่วนพูดประโยคเดิม"""
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})
    out = llm(messages, max_new_tokens=max_new_tokens, do_sample=False, no_repeat_ngram_size=8,
              tokenizer_encode_kwargs={"enable_thinking": False})  # Qwen3: ตอบทันที ไม่แสดงขั้นตอนคิด
    return out[0]["generated_text"][-1]["content"]`;
  BK.AI_PY = { detect_objects: DETECT_PY, show_image: SHOW_PY, ask_llm: ASK_PY };

  /* ---------------- tables from the model outputs (the same columns as pandas makes of the Python lists) ---------------- */
  const frame = (cols) => PB.DataFrame.fromColumns(Object.fromEntries(cols.map(([name, values, dtype]) => [name, { values, dtype }])));
  AI.labelsFrame = (out) => frame([['label', out.map((r) => String(r.label)), 'object'], ['score', out.map((r) => Number(r.score)), 'float64']]);
  AI.zeroShotFrame = (out) => frame([['score', out.map((r) => Number(r.score)), 'float64'], ['label', out.map((r) => String(r.label)), 'object']]);
  AI.objectsFrame = (found) => {
    const rows = found.map((d, i) => ({ i, label: String(d.label), score: Number(d.score), box: d.box || {} }));
    rows.sort((a, c) => c.score - a.score || a.i - c.i);
    if (!rows.length) return frame(['label', 'score', 'xmin', 'ymin', 'xmax', 'ymax'].map((c) => [c, [], 'object']));
    const box = (k) => rows.map((r) => Math.trunc(Number(r.box[k])));
    return frame([['label', rows.map((r) => r.label), 'object'], ['score', rows.map((r) => r.score), 'float64'], ['xmin', box('xmin'), 'int64'], ['ymin', box('ymin'), 'int64'], ['xmax', box('xmax'), 'int64'], ['ymax', box('ymax'), 'int64']]);
  };
  const OBJ_COLS = ['label', 'score', 'xmin', 'ymin', 'xmax', 'ymax'];

  /* ---------------- blocks ---------------- */
  /* pipeline(task, model=…): the task follows the model chosen in the menu */
  const taskLit = (m) => '"' + m.task + '"';
  def('pb_ai_pipeline', {
    cat: 'ai', out: true, th: TR('โหลดโมเดล AI'), py: 'pipeline({TASK}, model={MODEL})',
    f: { TASK: { t: 'label', def: taskLit(MODELS[0]) }, MODEL: { t: 'field', json: { type: 'field_pbaimodel', value: MODELS[0].id } } },
    tip: TR('โหลดโมเดล AI ที่ฝึกมาแล้วจาก Hugging Face ด้วย pipeline ของไลบรารี transformers: เลือกโมเดลแล้วงาน (task) จะเปลี่ยนตาม · ครั้งแรกต้องดาวน์โหลดไฟล์โมเดล (ขนาดอยู่ในเมนู) จากนั้นเบราว์เซอร์เก็บไว้ในแคช · ในเบราว์เซอร์ใช้โมเดลเดียวกันในรูปแบบ ONNX ผ่าน Transformers.js'),
    init() { this.setFieldValue(taskLit(modelOf(this.getFieldValue('MODEL'))), 'TASK'); },
    gen: (b) => { const m = modelOf(b.getFieldValue('MODEL')); Py.need('transformers', 'pipeline'); return [`pipeline(${Py.str(m.task)}, model=${Py.str(m.id)})`, python.Order.FUNCTION_CALL]; },
    *run(b, I) {
      const m = modelOf(b.getFieldValue('MODEL')), fresh = !AI.pipes.has(m.id), t0 = performance.now();
      const p = yield* wait(() => loadPipeline(m), TR`กำลังโหลดโมเดล ${m.name}…`);
      if (fresh) I.out.note(TR`โหลดโมเดล ${m.id} แล้ว · ในเบราว์เซอร์ใช้ ${m.web} (ONNX) บน ${p.device === 'webgpu' ? TR('การ์ดจอ (WebGPU)') : 'CPU (WebAssembly)'} · ${((performance.now() - t0) / 1000).toFixed(1)} วินาที · ครั้งต่อไปเปิดจากแคชของเบราว์เซอร์`, b);
      return p;
    },
    ex: (b, X) => { const m = modelOf(X.f(b, 'MODEL')), t = TASKS[m.task]; return T(X, `โมเดล AI สำเร็จรูป ${m.name} สำหรับงาน${/^[A-Za-z]/.test(t.th) ? ' ' : ''}${t.th} จาก Hugging Face (ดาวน์โหลดครั้งแรก ${sizeText(m)})`, `the ready-made ${m.name} model for ${t.en} from Hugging Face (about ${m.mb} MB to download the first time)`); },
  });
  def('pb_ai_image', {
    cat: 'ai', out: true, th: TR('รูปภาพ'), py: 'load_image({SRC})', f: { SRC: { t: 'field', json: { type: 'field_pbimage', text: IMAGES[0].url } } },
    tip: TR('เปิดรูปภาพจากลิงก์หรือจากไฟล์ที่อัปโหลด ได้รูปแบบ PIL (RGB) ที่โมเดลภาพใช้ได้ · รูปตัวอย่างอยู่ที่ Hugging Face · ใน Colab ให้อัปโหลดรูปของคุณที่แถบ Files ก่อนรัน'),
    gen: (b) => { Py.need('transformers.image_utils', 'load_image'); return [`load_image(${Py.str(b.getFieldValue('SRC') || '')})`, python.Order.FUNCTION_CALL]; },
    *run(b) { const src = b.getFieldValue('SRC'); return yield* wait(() => picture(src), TR('กำลังโหลดรูป…')); },
    ex: (b, X) => { const v = X.f(b, 'SRC'), s = IMAGES.find((x) => x.url === v); return T(X, `รูปภาพ ${s ? s.file + ' (' + s.th + ')' : shortName(v)}`, `the picture ${s ? s.file : shortName(v)}`); },
  });
  def('pb_ai_show', {
    cat: 'ai', th: TR('แสดงรูป'), py: 'show_image({IMG}, title={TITLE})', f: { IMG: { t: 'var', def: 'image' }, TITLE: { t: 'text', def: '' } },
    tip: TR('แสดงรูปภาพในหน้าผลลัพธ์ (ใน Python ใช้ plt.imshow ของ matplotlib)'),
    gen: (b, G) => { Py.need(PLT); Py.helper('show_image', SHOW_PY); const t = b.getFieldValue('TITLE'); return `show_image(${G.v(b, 'IMG')}${t ? `, title=${Py.str(t)}` : ''})\n`; },
    *run(b, I) { const img = yield* imageOf(I, b, 'IMG', true); I.out.chart({ kind: 'photo', title: b.getFieldValue('TITLE'), image: img }, b); },
    ex: (b, X) => T(X, `แสดงรูป ${X.v(b, 'IMG')}`, `show the picture ${X.v(b, 'IMG')}`),
  });
  def('pb_ai_classify', {
    cat: 'ai', out: true, th: TR('จำแนกภาพ'), py: 'pd.DataFrame({M}({IMG}, top_k={K}))', f: { M: { t: 'var', def: 'classifier' }, IMG: { t: 'var', def: 'image' }, K: { t: 'num', def: 5, min: 1, max: 20, prec: 1 } },
    cols: [['label', 'object'], ['score', 'float64']],
    tip: TR('ให้โมเดลจำแนกภาพบอกว่ารูปคืออะไร ได้ตาราง top_k แถว: label = ชื่อของในรูป (ภาษาอังกฤษ ตามชุดข้อมูล ImageNet) · score = ความมั่นใจ 0–1 เรียงจากมากไปน้อย'),
    gen: (b, G) => { Py.need(PD); return [`pd.DataFrame(${G.v(b, 'M')}(${G.v(b, 'IMG')}, top_k=${G.f(b, 'K')}))`, python.Order.FUNCTION_CALL]; },
    *run(b, I) {
      const p = pipeOf(I, b, 'M', 'image-classification'), img = yield* imageOf(I, b, 'IMG'), k = Number(b.getFieldValue('K'));
      const out = yield* wait(() => p.pipe(img.canvas, { top_k: k }), TR`${p.model.name} กำลังดูรูป…`);
      return AI.labelsFrame(out);
    },
    ex: (b, X) => T(X, `ตาราง ${X.f(b, 'K')} คำตอบที่ ${X.v(b, 'M')} มั่นใจที่สุดว่ารูป ${X.v(b, 'IMG')} คืออะไร (label = ชื่อ, score = ความมั่นใจ 0–1)`, `a table of the ${X.f(b, 'K')} labels ${X.v(b, 'M')} is most confident about for ${X.v(b, 'IMG')} (label, score 0–1)`),
  });
  def('pb_ai_zeroshot', {
    cat: 'ai', out: true, th: TR('จำแนกตามหมวดที่ตั้งเอง'), thBreak: true, py: 'pd.DataFrame({M}({IMG}, candidate_labels=[{LABELS}]))', f: { M: { t: 'var', def: 'clip' }, IMG: { t: 'var', def: 'image' }, LABELS: { t: 'text', def: 'tiger, cat, dog' } },
    cols: [['score', 'float64'], ['label', 'object']],
    tip: TR('zero-shot: ตั้งชื่อหมวดเอง (คั่นด้วยจุลภาค ใช้คำภาษาอังกฤษ) แล้ว CLIP บอกว่ารูปตรงกับหมวดไหน โดยไม่ต้องฝึกโมเดลใหม่ · score ของทุกหมวดรวมกันได้ 1'),
    gen: (b, G) => { Py.need(PD); return [`pd.DataFrame(${G.v(b, 'M')}(${G.v(b, 'IMG')}, candidate_labels=${Py.list(BK.splitCols(b.getFieldValue('LABELS')))}))`, python.Order.FUNCTION_CALL]; },
    *run(b, I) {
      const p = pipeOf(I, b, 'M', 'zero-shot-image-classification'), img = yield* imageOf(I, b, 'IMG');
      const labels = BK.splitCols(b.getFieldValue('LABELS'));
      if (!labels.length) throw PB.err('ValueError', 'candidate_labels must not be empty', TR('ยังไม่ได้ตั้งชื่อหมวด'), TR('พิมพ์ชื่อหมวดคั่นด้วยจุลภาค เช่น cat, dog, bird'));
      /* Python's default sentence ends with a full stop; Transformers.js's does not */
      const out = yield* wait(() => p.pipe(img.canvas, labels, { hypothesis_template: 'This is a photo of {}.' }), TR`${p.model.name} กำลังเทียบรูปกับหมวดที่ตั้ง…`);
      return AI.zeroShotFrame(out);
    },
    ex: (b, X) => T(X, `ความมั่นใจของ ${X.v(b, 'M')} ว่ารูป ${X.v(b, 'IMG')} ตรงกับแต่ละหมวด ${X.f(b, 'LABELS')} (รวมกันได้ 1)`, `how confident ${X.v(b, 'M')} is that ${X.v(b, 'IMG')} matches each of ${X.f(b, 'LABELS')} (adds up to 1)`),
  });
  def('pb_ai_detect', {
    cat: 'ai', out: true, th: TR('หาวัตถุในภาพ'), py: 'detect_objects({M}, {IMG}, threshold={TH})', f: { M: { t: 'var', def: 'detector' }, IMG: { t: 'var', def: 'image' }, TH: { t: 'num', def: 0.9, min: 0.05, max: 1 } },
    cols: OBJ_COLS.map((c, i) => [c, i === 0 ? 'object' : i === 1 ? 'float64' : 'int64']),
    tip: TR('ให้โมเดลหาวัตถุ (คน รถ สัตว์ ของใช้ 80 ชนิดของชุดข้อมูล COCO) ได้ตาราง 1 แถวต่อ 1 วัตถุ: ชนิด ความมั่นใจ และกรอบเป็นพิกเซล · threshold = ความมั่นใจขั้นต่ำ ยิ่งต่ำยิ่งเจอมากแต่ผิดมากขึ้น'),
    gen: (b, G) => { Py.need(PD); Py.helper('detect_objects', DETECT_PY); return [`detect_objects(${G.v(b, 'M')}, ${G.v(b, 'IMG')}, threshold=${Py.num(G.f(b, 'TH'))})`, python.Order.FUNCTION_CALL]; },
    *run(b, I) {
      const p = pipeOf(I, b, 'M', 'object-detection'), img = yield* imageOf(I, b, 'IMG'), th = Number(b.getFieldValue('TH'));
      const found = yield* wait(() => p.pipe(img.canvas, { threshold: th }), TR`${p.model.name} กำลังหาวัตถุ…`);
      return AI.objectsFrame(found);
    },
    ex: (b, X) => T(X, `ตารางวัตถุที่ ${X.v(b, 'M')} หาเจอในรูป ${X.v(b, 'IMG')} ด้วยความมั่นใจเกิน ${X.f(b, 'TH')} (ชนิด ความมั่นใจ และกรอบ)`, `the objects ${X.v(b, 'M')} finds in ${X.v(b, 'IMG')} with a score above ${X.f(b, 'TH')} (label, score and box)`),
  });
  def('pb_ai_show_boxes', {
    cat: 'ai', th: TR('แสดงรูปพร้อมกรอบวัตถุ'), py: 'show_image({IMG}, objects={OBJ})', f: { IMG: { t: 'var', def: 'image' }, OBJ: { t: 'var', def: 'objects' } },
    tip: TR('วาดกรอบและชื่อของวัตถุที่หาเจอทับบนรูป ใช้ตารางจากบล็อก "หาวัตถุในภาพ" detect_objects(…)'),
    gen: (b, G) => { Py.need(PLT); Py.helper('show_image', SHOW_PY); return `show_image(${G.v(b, 'IMG')}, objects=${G.v(b, 'OBJ')})\n`; },
    *run(b, I) {
      const img = yield* imageOf(I, b, 'IMG', true), name = I.vname(b, 'OBJ'), d = I.get(name);
      if (!(d instanceof PB.DataFrame)) throw PB.err('AttributeError', `'${PB.typeName(d)}' object has no attribute 'iterrows'`, TR`${name} ไม่ใช่ตาราง (DataFrame) แต่เป็น ${PB.typeName(d)}`, TR('ใช้ตารางที่ได้จากบล็อก "หาวัตถุในภาพ" detect_objects(…)'));
      for (const c of OBJ_COLS) if (!d.has(c)) throw PB.err('KeyError', `'${c}'`, TR`ตาราง ${name} ไม่มีคอลัมน์ ${c}`, TR('ใช้ตารางที่ได้จากบล็อก "หาวัตถุในภาพ" detect_objects(…)'));
      const col = (c) => d._data.get(c);
      const boxes = PB.range(d.nrows).map((i) => ({ label: PB.str(col('label')[i]), score: Number(col('score')[i]), xmin: Number(col('xmin')[i]), ymin: Number(col('ymin')[i]), xmax: Number(col('xmax')[i]), ymax: Number(col('ymax')[i]) }));
      I.out.chart({ kind: 'photo', title: '', image: img, boxes }, b);
    },
    ex: (b, X) => T(X, `แสดงรูป ${X.v(b, 'IMG')} พร้อมกรอบของวัตถุในตาราง ${X.v(b, 'OBJ')}`, `show ${X.v(b, 'IMG')} with the boxes of the objects in ${X.v(b, 'OBJ')}`),
  });

  /* ---------------- LLM ---------------- */
  /* the answer as it is written comes into the progress badge; the end of a long answer is what is shown */
  async function generate(p, messages, n) {
    const T = await transformers();
    let text = '', count = 0;
    const show = () => progress(TR`${p.model.name} กำลังตอบ (${count}/${n}): ` + text.replace(/\s+/g, ' ').slice(-48), n ? count / n : undefined);
    const streamer = new T.TextStreamer(p.pipe.tokenizer, { skip_prompt: true, skip_special_tokens: true, callback_function: (t) => { text += t; show(); }, token_callback_function: () => { count++; } });
    const out = await p.pipe(messages, { max_new_tokens: n, do_sample: false, no_repeat_ngram_size: 8, tokenizer_encode_kwargs: { enable_thinking: false }, streamer });
    const chat = out && out[0] && out[0].generated_text, last = Array.isArray(chat) ? chat[chat.length - 1] : null;
    return last && typeof last.content === 'string' ? last.content : String(chat || '');
  }
  AI.generate = generate;
  def('pb_ai_ask', {
    cat: 'ai', out: true, th: TR('ถาม LLM'), py: 'ask_llm({M}, {@PROMPT},\nsystem={SYS}, max_new_tokens={N})', f: { M: { t: 'var', def: 'llm' }, PROMPT: {}, SYS: { t: 'text', def: TR('ตอบเป็นภาษาไทย สั้นและเข้าใจง่าย') }, N: { t: 'num', def: 128, min: 1, max: 1024, prec: 1 } },
    tip: TR('ส่งคำถาม (prompt) ให้ LLM แล้วได้คำตอบเป็นข้อความ · system = คำสั่งกำกับวิธีตอบ (ปล่อยว่างได้) · max_new_tokens = ความยาวคำตอบสูงสุด 1 โทเคนประมาณ 1 คำ หรือส่วนของคำ · ถามซ้ำได้คำตอบเดิม เพราะโมเดลเลือกคำที่น่าจะเป็นที่สุดทุกครั้ง · LLM ตอบผิดได้ ควรตรวจคำตอบเสมอ'),
    gen: (b, G) => {
      Py.helper('ask_llm', ASK_PY);
      const s = b.getFieldValue('SYS');
      return [`ask_llm(${G.v(b, 'M')}, ${G.in(b, 'PROMPT', python.Order.NONE, '""')}${s ? `, system=${Py.str(s)}` : ''}, max_new_tokens=${G.f(b, 'N')})`, python.Order.FUNCTION_CALL];
    },
    *run(b, I) {
      const p = pipeOf(I, b, 'M', 'text-generation');
      const raw = yield* I.valRaw(b, 'PROMPT', ''), prompt = typeof raw === 'string' ? raw : PB.str(raw);
      const s = b.getFieldValue('SYS'), n = Number(b.getFieldValue('N'));
      const messages = (s ? [{ role: 'system', content: s }] : []).concat([{ role: 'user', content: prompt }]);
      return yield* wait(() => generate(p, messages, n), TR`${p.model.name} กำลังอ่านคำถาม…`);
    },
    ex: (b, X) => T(X, `คำตอบของ ${X.v(b, 'M')} ต่อคำถาม${X.in(b, 'PROMPT')} (ยาวไม่เกิน ${X.f(b, 'N')} โทเคน)`, `the answer of ${X.v(b, 'M')} to${X.in(b, 'PROMPT')} (at most ${X.f(b, 'N')} tokens)`),
  });

  /* the pip packages a program with these blocks needs */
  AI.pipFor = (code) => (/\bfrom transformers\b/.test(code) ? ' transformers torch pillow' + (/facebook\/detr-/.test(code) ? ' timm' : '') : '');
})();
