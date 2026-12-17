"""Version 3.11: ready-made AI models — the "AI สำเร็จรูป" blocks (pipeline, load_image, image classification,
object detection with boxes, zero-shot classification with labels of your own, asking an LLM).

No model is downloaded. The browser gets a stand-in for Transformers.js with the same API (pipeline(), the
progress callback, TextStreamer) and CPython a stand-in `transformers` package (pipeline, image_utils.load_image);
both give the same made-up answers. The sample pictures are JPEGs made here and served at their Hugging Face
addresses (with CORS, like Hugging Face), and the same files are what load_image opens in CPython.
1. Every AI sample project and programs with every AI block run in the app; the generated Python runs in CPython
   against the stand-in; every printed output must be the same text.
2. The run loop: a model loads once per page (a note the first time), the stop button ends a wait for a model,
   one LLM in memory, WebGPU → WebAssembly when the GPU fails, progress in the run badge, errors that say what to
   do (a model of another task, not a picture, no network, a picture not uploaded in this page), quiet runs (the
   value pickers) never start a model.
3. The interface: the toolbox category, the model menu and the task label that follows it, the picture picker,
   the gallery and the menu of sample projects, pip packages and the notebook's install cell, the photo in the
   HTML report, the English interface.
Run: python3 test/ai_test.py"""
import json, os, re, shutil, sys, tempfile, time
sys.path.insert(0, os.path.dirname(__file__))
from ui_smoke import route, PAGE, ROOT
from clean_test import py_prints, near, NUM
from playwright.sync_api import sync_playwright

ok_all = []
def check(label, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + label + (f' — {extra}' if extra else ''))
    ok_all.append(bool(cond)); return cond

TJS = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2'
IMG_BASE = 'https://huggingface.co/datasets/Xenova/transformers.js-docs/resolve/main/'
WORK = tempfile.mkdtemp(prefix='ai_test_')
IMGS = os.path.join(WORK, 'images'); os.makedirs(IMGS)
SIZES = {'tiger.jpg': (640, 427), 'cats.jpg': (640, 480), 'corgi.jpg': (500, 375), 'butterfly.jpg': (600, 400),
         'football-match.jpg': (800, 533), 'city-streets.jpg': (720, 480), 'savanna.jpg': (700, 467), 'airport.jpg': (640, 360),
         'my_photo.png': (320, 240)}
from PIL import Image, ImageDraw
for i, (name, (w, h)) in enumerate(SIZES.items()):
    im = Image.new('RGB', (w, h), (40 + 20 * i, 120, 200 - 15 * i)); d = ImageDraw.Draw(im)
    d.rectangle([w // 4, h // 4, w // 2, h // 2], fill=(230, 160, 30)); d.ellipse([w // 2, h // 3, w - 20, h - 20], fill=(20, 90, 40))
    im.save(os.path.join(IMGS, name))

# ---------------------------------------------------------------- the stand-ins (the same answers in both)
JS_MOCK = r'''
const log = (x) => (globalThis.__aiCalls = globalThis.__aiCalls || []).push(x);
export const env = { backends: { onnx: { wasm: {} } } };
export class TextStreamer { constructor(tokenizer, opts) { this.opts = opts || {}; } }
const LABELS = ['tiger, Panthera tigris', 'tiger cat', 'tabby, tabby cat', 'jaguar, panther, Panthera onca, Felis onca', 'lynx, catamount', 'Egyptian cat', 'leopard, Panthera pardus', 'cougar, puma'];
const SCORES = [0.8123, 0.1034, 0.0421, 0.0157, 0.0098, 0.0041, 0.0022, 0.0011];
const OBJECTS = [['person', 0.9712, 0.55, 0.15, 0.8, 0.9], ['person', 0.9981, 0.1, 0.2, 0.35, 0.95], ['sports ball', 0.9234, 0.45, 0.7, 0.52, 0.78], ['person', 0.8123, 0.86, 0.3, 0.97, 0.88]];
const short = (m) => m.split('/').pop().replace(/-ONNX$/, '');
export async function pipeline(task, model, opts = {}) {
  log({ kind: 'load', task, model, device: opts.device, dtype: opts.dtype });
  const cb = opts.progress_callback || (() => {});
  if (globalThis.__aiFail && globalThis.__aiFail(task, model, opts)) throw new Error(globalThis.__aiFailMessage || 'Failed to fetch');
  cb({ status: 'initiate', name: model, file: 'onnx/model_quantized.onnx' });
  cb({ status: 'progress', name: model, file: 'onnx/model_quantized.onnx', progress: 50, loaded: 5242880, total: 10485760 });
  if (globalThis.__aiDelay) await new Promise((r) => setTimeout(r, globalThis.__aiDelay));
  cb({ status: 'progress_total', name: model, progress: 100, loaded: 10485760, total: 10485760 });
  cb({ status: 'ready', task, model });
  const fn = async (input, a, c) => {
    log({ kind: 'call', task, model, input: input && input.tagName ? input.tagName + ' ' + input.width + 'x' + input.height : typeof input, args: a && !Array.isArray(a) ? Object.keys(a).filter((k) => k !== 'streamer').map((k) => k + '=' + JSON.stringify(a[k])).join(',') + (a.streamer ? ',streamer' : '') : JSON.stringify(a), more: c ? Object.keys(c).map((k) => k + '=' + JSON.stringify(c[k])).join(',') : '' });
    if (task === 'image-classification') { const k = Math.min(a && a.top_k != null ? a.top_k : 5, LABELS.length), r = (input.width + input.height) % LABELS.length; return LABELS.map((l, i) => ({ label: LABELS[(i + r) % LABELS.length], score: SCORES[i] })).slice(0, k); }
    if (task === 'object-detection') { const th = a && a.threshold != null ? a.threshold : 0.9, w = input.width, h = input.height; return OBJECTS.filter((o) => o[1] > th).map(([label, score, x0, y0, x1, y1]) => ({ score, label, box: { xmin: (x0 * w) | 0, ymin: (y0 * h) | 0, xmax: (x1 * w) | 0, ymax: (y1 * h) | 0 } })); }
    if (task === 'zero-shot-image-classification') { const labels = a, raw = labels.map((l) => l.length + 1), t = raw.reduce((s, x) => s + x, 0); return labels.map((l, i) => ({ score: raw[i] / t, label: l })).sort((p, q) => q.score - p.score); }
    if (task === 'text-generation') {
      const o = a || {}, sys = input.find((m) => m.role === 'system'), user = input[input.length - 1].content;
      const text = `(${short(model)}) ${user} | system=${sys ? sys.content : ''} | max_new_tokens=${o.max_new_tokens}`;
      if (o.streamer) for (const w of text.split(' ')) { if (o.streamer.opts.token_callback_function) o.streamer.opts.token_callback_function([1n]); if (o.streamer.opts.callback_function) o.streamer.opts.callback_function(w + ' '); }
      return [{ generated_text: input.concat([{ role: 'assistant', content: text }]) }];
    }
    throw new Error('task ' + task);
  };
  fn.tokenizer = { name: 'tokenizer' };
  fn.dispose = async () => { log({ kind: 'dispose', model }); };
  return fn;
}
'''
MOCK = os.path.join(WORK, 'mock'); os.makedirs(os.path.join(MOCK, 'transformers'))
open(os.path.join(MOCK, 'transformers', '__init__.py'), 'w', encoding='utf-8').write(r'''
"""stand-in for the transformers library: the same made-up answers as the browser's stand-in for Transformers.js"""
from .image_utils import load_image
LABELS = ["tiger, Panthera tigris", "tiger cat", "tabby, tabby cat", "jaguar, panther, Panthera onca, Felis onca", "lynx, catamount", "Egyptian cat", "leopard, Panthera pardus", "cougar, puma"]
SCORES = [0.8123, 0.1034, 0.0421, 0.0157, 0.0098, 0.0041, 0.0022, 0.0011]
OBJECTS = [("person", 0.9712, 0.55, 0.15, 0.8, 0.9), ("person", 0.9981, 0.1, 0.2, 0.35, 0.95), ("sports ball", 0.9234, 0.45, 0.7, 0.52, 0.78), ("person", 0.8123, 0.86, 0.3, 0.97, 0.88)]
KNOWN = {"image-classification": {"google/mobilenet_v2_1.0_224", "google/vit-base-patch16-224"}, "object-detection": {"hustvl/yolos-tiny", "facebook/detr-resnet-50"},
         "zero-shot-image-classification": {"openai/clip-vit-base-patch32"}, "text-generation": {"HuggingFaceTB/SmolLM2-135M-Instruct", "Qwen/Qwen2.5-0.5B-Instruct", "Qwen/Qwen3-0.6B"}}
MOD = {"image-classification": "image_classification.ImageClassificationPipeline", "object-detection": "object_detection.ObjectDetectionPipeline",
       "zero-shot-image-classification": "zero_shot_image_classification.ZeroShotImageClassificationPipeline", "text-generation": "text_generation.TextGenerationPipeline"}
class Pipeline:
    def __init__(self, task, model):
        self.task, self.model = task, model
    def __repr__(self):
        return f"<transformers.pipelines.{MOD[self.task]} object at {hex(id(self))}>"
    def __call__(self, inputs, *args, **kw):
        if self.task != "text-generation" and isinstance(inputs, str):
            inputs = load_image(inputs)
        if self.task == "image-classification":
            w, h = inputs.size; k = min(kw.get("top_k", 5), len(LABELS)); r = (w + h) % len(LABELS)
            return [{"label": LABELS[(i + r) % len(LABELS)], "score": SCORES[i]} for i in range(len(LABELS))][:k]
        if self.task == "object-detection":
            w, h = inputs.size; th = kw.get("threshold", 0.5)
            return [{"score": s, "label": l, "box": {"xmin": int(x0 * w), "ymin": int(y0 * h), "xmax": int(x1 * w), "ymax": int(y1 * h)}} for l, s, x0, y0, x1, y1 in OBJECTS if s > th]
        if self.task == "zero-shot-image-classification":
            labels = kw["candidate_labels"]; raw = [len(l) + 1 for l in labels]; t = sum(raw)
            return [{"score": s, "label": l} for s, l in sorted(zip([r / t for r in raw], labels), key=lambda x: -x[0])]
        if self.task == "text-generation":
            assert kw.get("do_sample") is False and kw.get("no_repeat_ngram_size") == 8 and kw.get("tokenizer_encode_kwargs") == {"enable_thinking": False}, kw
            sys_ = [m["content"] for m in inputs if m["role"] == "system"]; user = inputs[-1]["content"]
            name = self.model.split("/")[-1].removesuffix("-ONNX")
            text = f"({name}) {user} | system={sys_[0] if sys_ else ''} | max_new_tokens={kw['max_new_tokens']}"
            return [{"generated_text": inputs + [{"role": "assistant", "content": text}]}]
def pipeline(task, model=None, **kw):
    assert model in KNOWN[task], (task, model)
    return Pipeline(task, model)
''')
open(os.path.join(MOCK, 'transformers', 'image_utils.py'), 'w', encoding='utf-8').write(f'''
import os
from PIL import Image
def load_image(image, timeout=None):
    name = image.split("?")[0].rsplit("/", 1)[-1]
    return Image.open(os.path.join({IMGS!r}, name)).convert("RGB")
''')

state = {'fail_lib': False}
def ai_route(page):
    def handler(r):
        url = r.request.url
        if url == TJS:
            if state['fail_lib']: return r.abort()
            return r.fulfill(body=JS_MOCK, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'text/javascript'})
        if url.startswith(IMG_BASE):
            name = url[len(IMG_BASE):].split('?')[0]
            path = os.path.join(IMGS, name)
            if not os.path.exists(path): return r.fulfill(status=404, body='not found', headers={'Access-Control-Allow-Origin': '*'})
            return r.fulfill(path=path, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'image/jpeg'})
        return r.fallback()
    page.route('**/*', handler)

BUILD = '''async (body) => {
  const R = PB.R, V = (n) => ({ name: n }), B = R.b, S = { set: R.set, print: R.print, print2: R.print2, text: R.text, num: R.num, get: R.get };
  const IMG = (f) => PB.ai.IMG_BASE + f;
  PB.ui.loadProgram(R.program(eval('[' + body + ']')), { run: false });
  await PB.ui.run();
}'''
RESULT = '''() => ({ errors: Array.from(document.querySelectorAll('#out-body .cell.error .err-box')).map((c) => c.querySelector('.err-py').textContent + ' / ' + c.querySelector('.err-title').textContent + ((c.querySelector('.err-hint') || {}).textContent || '')),
  prints: PB.ui.out.log.filter((e) => e.kind === 'print').map((e) => e.text),
  charts: PB.ui.out.log.filter((e) => e.kind === 'chart').map((e) => e.chart),
  notes: Array.from(document.querySelectorAll('#out-body .cell.note')).map((c) => c.innerText),
  status: document.querySelector('#run-status').textContent })'''

PROGRAMS = {
    'all_image_blocks': r'''
      S.set('classifier', B('pb_ai_pipeline', { MODEL: 'google/vit-base-patch16-224' })),
      S.print(S.get('classifier')),
      S.set('image', B('pb_ai_image', { SRC: IMG('savanna.jpg') })),
      S.print(S.get('image')),
      B('pb_ai_show', { IMG: V('image'), TITLE: 'savanna' }),
      S.set('results', B('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 3 })),
      S.print(S.get('results')),
      S.print(B('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 20 })),
      S.print2('top:', B('pb_cell', { DF: V('results'), COL: 'label', N: 0 })),
      S.set('detector', B('pb_ai_pipeline', { MODEL: 'facebook/detr-resnet-50' })),
      S.set('objects', B('pb_ai_detect', { M: V('detector'), IMG: V('image'), TH: 0.95 })),
      S.print(S.get('objects')),
      S.set('objects', B('pb_ai_detect', { M: V('detector'), IMG: V('image'), TH: 0.5 })),
      S.print(S.get('objects')),
      B('pb_ai_show_boxes', { IMG: V('image'), OBJ: V('objects') }),
      S.print(B('pb_ai_detect', { M: V('detector'), IMG: V('image'), TH: 1 })),
      S.print(B('pb_series_stat', { DF: V('objects'), COL: 'label', FN: 'value_counts' })),
      S.set('clip', B('pb_ai_pipeline', { MODEL: 'openai/clip-vit-base-patch32' })),
      S.print(B('pb_ai_zeroshot', { M: V('clip'), IMG: V('image'), LABELS: 'an elephant, a zebra, grass, a car' })),
      S.set('url', S.text(IMG('corgi.jpg'))),
      S.print(B('pb_ai_classify', { M: V('classifier'), IMG: V('url'), K: 2 })),
    ''',
    'all_llms': r'''
      S.set('llm', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' })),
      S.print(S.get('llm')),
      S.print(B('pb_ai_ask', { M: V('llm'), SYS: '', N: 32 }, { PROMPT: S.text('What is a neural network?') })),
      S.set('llm', B('pb_ai_pipeline', { MODEL: 'Qwen/Qwen3-0.6B' })),
      S.set('answer', B('pb_ai_ask', { M: V('llm'), SYS: 'ตอบสั้น ๆ', N: 64 }, { PROMPT: S.text('ปัญญาประดิษฐ์คืออะไร') })),
      S.print(S.get('answer')),
      S.print2('ยาว', B('pb_len', {}, { X: S.get('answer') })),
      S.print(B('pb_ai_ask', { M: V('llm'), SYS: 'x', N: 8 }, { PROMPT: S.num(42) })),
    ''',
}

def run_app(page, js, arg=None):
    page.evaluate('() => { globalThis.__aiCalls = []; }')
    page.evaluate(js, arg) if arg is not None else page.evaluate(js)
    return page.evaluate(RESULT)

def compare(name, res, code):
    pys, err = py_prints('import sys\nsys.path.insert(0, %r)\n' % MOCK + code)
    if not check(f'{name}: the generated Python runs in CPython (stand-in transformers)', pys is not None, (err or '')[-1200:]): return
    check(f'{name}: as many prints in the app as in Python', len(pys) == len(res['prints']), f'app {len(res["prints"])} · python {len(pys)}')
    bad = []
    pys = [re.sub(r' at 0x[0-9a-fA-F]+>', '>', q) for q in pys]
    for i, (a, q) in enumerate(zip(res['prints'], pys)):
        if a != q and not near(a, q): bad.append(f'#{i}\n--- app ---\n{a[:900]}\n--- python ---\n{q[:900]}')
    check(f'{name}: every printed output is the same text in the app and in Python ({len(pys)} prints)', not bad, '\n'.join(bad[:3]))

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 1360, 'height': 860})
        errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
        route(page); ai_route(page)
        page.goto(PAGE); page.wait_for_function('document.body.classList.contains("ready")', timeout=20000); page.wait_for_function('!PB.ui.running', timeout=60000)
        # headless Chrome may or may not have a GPU adapter: make the first runs take the WebAssembly path
        page.evaluate('() => { PB.ai.device = "wasm"; }')

        # ---------- 1. sample projects and programs: app vs CPython ----------
        ids = page.evaluate('PB.AI_SAMPLES.map((s) => s.id)')
        check('four AI sample projects, kept apart from PB.SAMPLES (which still has 13)', ids == ['ai_classify', 'ai_detect', 'ai_zeroshot', 'ai_llm'] and page.evaluate('PB.SAMPLES.length') == 13, str(ids))
        for sid in ids:
            res = run_app(page, '''async (sid) => { PB.ui.loadProgram(PB.AI_SAMPLES.find((s) => s.id === sid).build(), { run: false }); await PB.ui.run(); }''', sid)
            print(f'== {sid}: {len(res["prints"])} prints · charts {res["charts"]} · {res["status"]}')
            check(f'{sid}: runs without errors', not res['errors'], str(res['errors']))
            compare(sid, res, page.evaluate('PB.ui.fullScript("none")'))
        for name, body in PROGRAMS.items():
            if name == 'all_llms': page.evaluate('() => PB.ai.pipes.clear()')     # the LLMs of the samples above are not counted
            res = run_app(page, BUILD, body)
            print(f'== {name}: {len(res["prints"])} prints · charts {res["charts"]} · {res["status"]}')
            check(f'{name}: runs without errors', not res['errors'], str(res['errors']))
            compare(name, res, page.evaluate('PB.ui.fullScript("none")'))
            if name == 'all_image_blocks':
                check('all_image_blocks: show_image and the boxes are photo charts', res['charts'] == ['photo', 'photo'], str(res['charts']))
                calls = page.evaluate('globalThis.__aiCalls')
                check('a link in a variable works as the picture of a model (as in Python)', any(c['kind'] == 'call' and c['task'] == 'image-classification' and c['input'] == 'CANVAS 500x375' for c in calls), json.dumps(calls)[:600])
                check('zero-shot uses Python\'s default sentence "This is a photo of {}."', any('hypothesis_template="This is a photo of {}."' in (c.get('more') or '') for c in calls), json.dumps([c for c in calls if c['task'].startswith('zero')]))
                loads = [(c['model'], c['device'], c['dtype']) for c in calls if c['kind'] == 'load']
                check('the other image models load with WebAssembly and 8-bit weights', loads and all(d == 'wasm' and t == ('fp32' if 'mobilenet' in m else 'q8') for m, d, t in loads), str(loads))
            if name == 'all_llms':
                calls = page.evaluate('globalThis.__aiCalls')
                gen = [c for c in calls if c['kind'] == 'call']
                check('the LLM is asked with do_sample=false, no_repeat_ngram_size=8, enable_thinking=false and a streamer', gen and all('do_sample=false' in c['args'] and 'no_repeat_ngram_size=8' in c['args'] and 'tokenizer_encode_kwargs={"enable_thinking":false}' in c['args'] and c['args'].endswith('streamer') for c in gen), json.dumps(gen)[:600])
                check('two LLMs can stay in memory (to compare them): loading Qwen3 keeps SmolLM2', not any(c['kind'] == 'dispose' for c in calls), json.dumps(calls)[:600])
                res = run_app(page, BUILD, r'''S.set('a', B('pb_ai_pipeline', { MODEL: 'Qwen/Qwen2.5-0.5B-Instruct' })), S.set('b', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' })),
                  S.print(B('pb_ai_ask', { M: V('b'), SYS: '', N: 8 }, { PROMPT: S.text('hi') })), S.print(B('pb_ai_ask', { M: V('a'), SYS: '', N: 8 }, { PROMPT: S.text('hi') }))''')
                calls = page.evaluate('globalThis.__aiCalls')
                check('a third LLM closes the one loaded first, and the two in use both answer', [c['model'] for c in calls if c['kind'] == 'dispose'] == ['HuggingFaceTB/SmolLM2-135M-Instruct', 'onnx-community/Qwen3-0.6B-ONNX'] and not res['errors'] and len(res['prints']) == 2, json.dumps(calls)[:600] + str(res['errors']))
                page.evaluate('() => PB.ai.pipes.clear()')
                res = run_app(page, BUILD, r'''S.set('c', B('pb_ai_pipeline', { MODEL: 'Qwen/Qwen3-0.6B' })), S.set('d', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' })), S.set('e', B('pb_ai_pipeline', { MODEL: 'Qwen/Qwen2.5-0.5B-Instruct' })), S.print(B('pb_ai_ask', { M: V('c'), SYS: '', N: 8 }, { PROMPT: S.text('hi') }))''')
                check('asking a closed LLM: RuntimeError that says to load it again', res['errors'] and res['errors'][0].startswith('RuntimeError') and 'ครั้งละ 2 ตัว' in res['errors'][0], str(res['errors']))

        # ---------- 2. the run loop ----------
        page.evaluate('() => { PB.ai.pipes.clear(); }')
        body = r'''S.set('classifier', B('pb_ai_pipeline', { MODEL: 'google/mobilenet_v2_1.0_224' })), S.set('image', B('pb_ai_image', { SRC: IMG('tiger.jpg') })), S.print(B('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 2 }))'''
        r1 = run_app(page, BUILD, body); c1 = page.evaluate('globalThis.__aiCalls')
        r2 = run_app(page, BUILD, body); c2 = page.evaluate('globalThis.__aiCalls')
        check('the first run loads the model and says so (in the browser: the ONNX copy, on the CPU)', len([c for c in c1 if c['kind'] == 'load']) == 1 and any('onnx-community/mobilenet_v2_1.0_224' in n and 'WebAssembly' in n for n in r1['notes']), str(r1['notes']))
        check('MobileNetV2 is loaded with WebAssembly and 32-bit weights (its 8-bit copy answers wrongly)', any(c['kind'] == 'load' and c['device'] == 'wasm' and c['dtype'] == 'fp32' for c in c1), json.dumps(c1)[:400])
        check('running again uses the loaded model: no new load, no note, the same output', not [c for c in c2 if c['kind'] == 'load'] and not r2['notes'] and r1['prints'] == r2['prints'], f'{c2} {r2["notes"]}')
        # progress in the run badge while a model loads; the stop button ends the wait
        page.evaluate('() => { PB.ai.pipes.clear(); globalThis.__aiDelay = 1500; }')
        page.evaluate('''(body) => { const R = PB.R, V = (n) => ({ name: n }), B = R.b, S = { set: R.set, print: R.print, get: R.get }; const IMG = (f) => PB.ai.IMG_BASE + f;
          PB.ui.loadProgram(R.program(eval('[' + body + ']')), { run: false }); window.__runP = PB.ui.run(); }''', body)
        page.wait_for_timeout(700)
        badge = page.evaluate("document.querySelector('#run-badge').innerText")
        check('the run badge shows the download of the model', 'MobileNetV2' in badge and 'MB' in badge, badge)
        page.click('.btn-stop'); page.evaluate('() => window.__runP')
        res = page.evaluate(RESULT)
        check('the stop button ends the wait for the model at once', any(e.startswith('KeyboardInterrupt') for e in res['errors']) and not page.evaluate('PB.ui.running'), str(res))
        page.evaluate('() => { globalThis.__aiDelay = 0; }')
        page.wait_for_timeout(1200)
        res = run_app(page, BUILD, body)
        check('after a stop the next run uses the model whose download went on', not res['errors'] and len(res['prints']) == 1 and not [c for c in page.evaluate('globalThis.__aiCalls') if c['kind'] == 'load'], str(res))
        # WebGPU first for LLMs; when it fails, WebAssembly
        page.evaluate('''() => { PB.ai.pipes.clear(); PB.ai.device = 'auto'; Object.defineProperty(navigator, 'gpu', { configurable: true, value: { requestAdapter: async () => ({ features: new Set(['shader-f16']) }) } });
          globalThis.__aiFail = (task, model, opts) => opts.device === 'webgpu'; }''')
        res = run_app(page, BUILD, r'''S.set('llm', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' })), S.print(B('pb_ai_ask', { M: V('llm'), SYS: '', N: 16 }, { PROMPT: S.text('hi') }))''')
        loads = [(c['device'], c['dtype']) for c in page.evaluate('globalThis.__aiCalls') if c['kind'] == 'load']
        check('an LLM tries WebGPU (4-bit) first and falls back to WebAssembly (8-bit)', loads == [('webgpu', 'q4f16'), ('wasm', 'q8')] and not res['errors'] and any('WebAssembly' in n for n in res['notes']), f'{loads} {res}')
        page.evaluate('''() => { PB.ai.pipes.clear(); globalThis.__aiFail = null; }''')
        res = run_app(page, BUILD, r'''S.set('llm', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' }))''')
        check('with a working GPU the LLM runs on WebGPU and the note says so', [(c['device'], c['dtype']) for c in page.evaluate('globalThis.__aiCalls') if c['kind'] == 'load'] == [('webgpu', 'q4f16')] and any('WebGPU' in n for n in res['notes']), str(res['notes']))
        page.evaluate('''() => { delete navigator.gpu; PB.ai.device = 'wasm'; }''')
        # errors that say what to do
        def err_of(body):
            res = run_app(page, BUILD, body)
            return res['errors'][0] if res['errors'] else ''
        e = err_of(r'''S.set('llm', B('pb_ai_pipeline', { MODEL: 'HuggingFaceTB/SmolLM2-135M-Instruct' })), S.set('image', B('pb_ai_image', { SRC: IMG('tiger.jpg') })), S.print(B('pb_ai_classify', { M: V('llm'), IMG: V('image'), K: 2 }))''')
        check('a model of another task: ValueError naming both tasks', e.startswith('ValueError') and 'text-generation' in e and 'LLM' in e, e)
        e = err_of(r'''S.set('classifier', S.num(3)), S.set('image', B('pb_ai_image', { SRC: IMG('tiger.jpg') })), S.print(B('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 2 }))''')
        check("not a model: TypeError 'int' object is not callable", e.startswith("TypeError: 'int' object is not callable") and 'โหลดโมเดล AI' in e, e)
        e = err_of(r'''S.set('classifier', B('pb_ai_pipeline', { MODEL: 'google/mobilenet_v2_1.0_224' })), S.set('image', S.num(1)), S.print(B('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 2 }))''')
        check('not a picture: TypeError with what to use instead', e.startswith('TypeError') and 'load_image' in e, e)
        e = err_of(r'''S.set('image', S.text('https://example.com/x.jpg')), B('pb_ai_show', { IMG: V('image'), TITLE: '' })''')
        check('show_image needs a picture, not a link (plt.imshow cannot open links)', e.startswith('TypeError') and 'ไม่ใช่รูปภาพ' in e, e)
        e = err_of(r'''S.set('image', B('pb_ai_image', { SRC: 'not_uploaded.jpg' }))''')
        check('a picture that is not uploaded in this page: ValueError and what to do', e.startswith('ValueError') and 'not_uploaded.jpg' in e and 'อัปโหลด' in e, e)
        e = err_of(r'''S.set('image', B('pb_ai_image', { SRC: IMG('no-such-file.jpg') }))''')
        check('a link that is not a picture: OSError cannot identify image file', e.startswith("OSError: cannot identify image file 'no-such-file.jpg'"), e)
        e = err_of(r'''S.set('image', B('pb_ai_image', { SRC: IMG('tiger.jpg') })), S.set('objects', S.num(1)), B('pb_ai_show_boxes', { IMG: V('image'), OBJ: V('objects') })''')
        check('boxes from something that is not a table: AttributeError', e.startswith("AttributeError: 'int' object has no attribute 'iterrows'"), e)
        e = err_of(r'''S.set('clip', B('pb_ai_pipeline', { MODEL: 'openai/clip-vit-base-patch32' })), S.set('image', B('pb_ai_image', { SRC: IMG('tiger.jpg') })), S.print(B('pb_ai_zeroshot', { M: V('clip'), IMG: V('image'), LABELS: ' , ' }))''')
        check('zero-shot without labels: ValueError', e.startswith('ValueError: candidate_labels must not be empty'), e)
        page.evaluate('''() => { PB.ai.pipes.clear(); globalThis.__aiFail = (task, model) => model === 'Xenova/yolos-tiny'; globalThis.__aiFailMessage = 'Failed to fetch'; }''')
        e = err_of(r'''S.set('detector', B('pb_ai_pipeline', { MODEL: 'hustvl/yolos-tiny' }))''')
        check('a model that cannot be downloaded: OSError and what to do', e.startswith("OSError: Can't load the model 'Xenova/yolos-tiny'") and 'huggingface.co' in e, e)
        check('a failed load is not kept: the next run tries again', page.evaluate("!PB.ai.pipes.has('hustvl/yolos-tiny')"))
        page.evaluate('''(u) => { globalThis.__aiFail = null; PB.ai.lib = null; PB.ai.pipes.clear(); PB.ai.url = u + '?offline'; }''', TJS)
        e = err_of(r'''S.set('detector', B('pb_ai_pipeline', { MODEL: 'hustvl/yolos-tiny' }))''')
        check('no internet for Transformers.js: ConnectionError in Thai', e.startswith('ConnectionError') and 'อินเทอร์เน็ต' in e, e)
        page.evaluate('''(u) => { PB.ai.lib = null; PB.ai.url = u; }''', TJS)
        res = run_app(page, BUILD, r'''S.set('detector', B('pb_ai_pipeline', { MODEL: 'hustvl/yolos-tiny' }))''')
        check('once the network is back the library loads on the next run', not res['errors'], str(res))
        run_app(page, BUILD, r'''S.set('classifier', B('pb_ai_pipeline', { MODEL: 'google/mobilenet_v2_1.0_224' }))''')
        e = page.evaluate('''async () => { const p = await PB.ai.pipes.get('google/mobilenet_v2_1.0_224'); const keep = p.pipe; p.pipe = async () => { throw new Error('WebGPU device lost'); };
            const R = PB.R, V = (n) => ({ name: n }), IMG = (f) => PB.ai.IMG_BASE + f;
            PB.ui.loadProgram(R.program([R.set('classifier', R.b('pb_ai_pipeline', { MODEL: 'google/mobilenet_v2_1.0_224' })), R.set('image', R.b('pb_ai_image', { SRC: IMG('tiger.jpg') })), R.print(R.b('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 2 }))]), { run: false });
            await PB.ui.run(); p.pipe = keep; const c = document.querySelector('#out-body .cell.error'); return c ? c.innerText : ''; }''')
        check('an error while a model runs: RuntimeError with a Thai explanation and the block to go to', 'RuntimeError: WebGPU device lost' in e and 'โมเดล AI ทำงานไม่สำเร็จ' in e and 'ไปที่บล็อกที่ผิดพลาด' in e, e)
        # a quiet run (value picker of a later block) never starts a model
        page.evaluate('''() => { PB.ai.pipes.clear(); PB.ai.pictures.clear(); }''')
        r = page.evaluate('''() => { globalThis.__aiCalls = []; const R = PB.R, V = (n) => ({ name: n }), IMG = (f) => PB.ai.IMG_BASE + f;
            PB.ui.loadProgram(R.program([R.set('classifier', R.b('pb_ai_pipeline', { MODEL: 'google/mobilenet_v2_1.0_224' })), R.set('image', R.b('pb_ai_image', { SRC: IMG('tiger.jpg') })),
              R.set('results', R.b('pb_ai_classify', { M: V('classifier'), IMG: V('image'), K: 3 })), R.set('top', R.b('pb_filter', { DF: V('results'), COL: 'label', OP: '==' }, { VAL: R.text('x') }))]), { run: false });
            const f = PB.ui.ws.getAllBlocks(false).find((b) => b.type === 'pb_filter'); const info = PB.schema.valuesAt(f, 'results', 'label', 800);
            return { info: info && info.from, calls: globalThis.__aiCalls.length, cols: PB.schema.columns(f, 'results').cols.map((c) => c.name + ':' + c.hint) }; }''')
        check('the columns of an AI table are known before a run (label, score)', r['cols'] == ['label:object', 'score:float64'], str(r))
        check('a quiet run for a value picker does not load or run a model', r['calls'] == 0, str(r))
        # PB.runSync (tests and small jobs) gets a clear error instead of a hang
        e = page.evaluate('''() => { const ws = PB.ui.ws; const it = new PB.Interp(ws, { note() {}, print() {}, chart() {} }); try { PB.runSync(it.run()); return 'no error'; } catch (e) { return e.pyType + ': ' + e.message + ' / ' + e.thai; } }''')
        check('without the run loop an AI block stops with a RuntimeError in Thai', e.startswith('RuntimeError') and 'รัน' in e, e)

        # ---------- 3. the interface ----------
        page.evaluate('() => PB.ui.loadProgram({ blocks: { languageVersion: 0, blocks: [] } })')
        tb = page.evaluate('''() => { const t = PB.makeToolbox(), ai = t.contents.find((c) => c.categorystyle === 'c_ai');
            return ai ? { name: ai.name, subs: ai.contents.map((c) => c.name), blocks: ai.contents.flatMap((c) => c.contents).filter((x) => x.kind === 'block').length } : null; }''')
        check('toolbox: category "AI สำเร็จรูป" with "AI ภาพ" and "LLM ถาม-ตอบ"', tb and tb['name'] == 'AI สำเร็จรูป' and tb['subs'] == ['AI ภาพ', 'LLM ถาม-ตอบ'] and tb['blocks'] >= 15, str(tb))
        r = page.evaluate('''() => { const ws = PB.ui.ws, out = {};
            for (const id of PB.ai.MODELS.map((m) => m.id)) { const b = ws.newBlock('pb_ai_pipeline'); b.setFieldValue(id, 'MODEL'); out[id] = [b.getFieldValue('TASK'), b.getField('MODEL').getText(), PB.blockPython(b)]; b.dispose(); }
            const st = Blockly.serialization.blocks.save((() => { const b = ws.newBlock('pb_ai_pipeline'); b.setFieldValue('Qwen/Qwen3-0.6B', 'MODEL'); return b; })());
            ws.clear(); st.fields.TASK = '"image-classification"'; const b2 = Blockly.serialization.blocks.append(st, ws);
            out.loaded = b2.getFieldValue('TASK'); out.menu = b2.getField('MODEL').getOptions(false).map((o) => (Array.isArray(o) ? o[0] : '---'));
            out.bad = (() => { try { b2.setFieldValue('nope/nope', 'MODEL'); } catch (e) {} return b2.getFieldValue('MODEL'); })();
            ws.clear(); return out; }''')
        check('the task label follows the model, the block shows the model as a Python string', all(r[m['id']][0] == '"%s"' % m['task'] and r[m['id']][1] == '"%s"' % m['id'] and r[m['id']][2] == f'pipeline("{m["task"]}", model="{m["id"]}")' for m in page.evaluate('PB.ai.MODELS')), json.dumps(r)[:900])
        check('a saved block with a stale task label gets the right one when it loads', r['loaded'] == '"text-generation"', r['loaded'])
        check('the model menu: task · name — what it is good at (size), tasks separated', len(r['menu']) == 11 and r['menu'][0].startswith('จำแนกภาพ · MobileNetV2 — ') and '(14 MB)' in r['menu'][0] and r['menu'].count('---') == 3 and 'ประมาณ 618 MB' in r['menu'][-1], str(r['menu']))
        check('an unknown model id is refused', r['bad'] == 'Qwen/Qwen3-0.6B', r['bad'])
        # the picture picker
        page.evaluate('() => PB.ui.loadProgram(PB.R.program([PB.R.set("image", PB.R.b("pb_ai_image"))]))'); page.wait_for_timeout(300)
        page.evaluate('''() => { const b = PB.ui.ws.getAllBlocks(false).find((x) => x.type === 'pb_ai_image'); b.getField('SRC').showEditor_(); }'''); page.wait_for_timeout(300)
        pk = page.evaluate('''() => { const d = Blockly.DropDownDiv.getContentDiv(); return { items: Array.from(d.querySelectorAll('.pb-picker-item')).map((x) => x.innerText.replace(/\\n/g, ' ')), up: (d.querySelector('.pb-picker-upload') || {}).textContent, own: (d.querySelector('.pb-picker-link') || {}).textContent }; }''')
        check('the picture picker lists the 8 sample pictures, an upload button and "type a link"', len(pk['items']) == 8 and pk['items'][0].startswith('tiger.jpg') and 'อัปโหลดรูป' in (pk['up'] or '') and pk['own'] == 'พิมพ์ลิงก์รูปเอง', str(pk))
        page.click('.pb-picker-item:has-text("corgi.jpg")'); page.wait_for_timeout(200)
        r = page.evaluate('''() => { const b = PB.ui.ws.getAllBlocks(false).find((x) => x.type === 'pb_ai_image'); return [b.getFieldValue('SRC'), b.getField('SRC').getText(), PB.ui.fullScript('none')]; }''')
        check('picking a sample sets its full link; the block shows a short name', r[0] == IMG_BASE + 'corgi.jpg' and r[1] == '"…/corgi.jpg"' and f'image = load_image("{IMG_BASE}corgi.jpg")' in r[2] and 'from transformers.image_utils import load_image' in r[2], str(r)[:400])
        # an uploaded picture: kept in the page, read by load_image next to the code, packed into the .zip
        b64 = __import__('base64').b64encode(open(os.path.join(IMGS, 'my_photo.png'), 'rb').read()).decode()
        r = page.evaluate('''async (b64) => { const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)); const name = await PB.ai.addUpload(new File([bin], 'my_photo.png', { type: 'image/png' }));
            const R = PB.R; PB.ui.loadProgram(R.program([R.set('image', R.b('pb_ai_image', { SRC: name })), R.print(R.get('image'))]), { run: false });
            await PB.ui.run(); return { log: PB.ui.out.log.map((e) => e.text || e.kind), code: PB.ui.fullScript('none') }; }''', b64)
        check('an uploaded picture opens by its name; Python reads it with load_image("my_photo.png")', r['log'][-1] == '<PIL.Image.Image image mode=RGB size=320x240>' and 'load_image("my_photo.png")' in r['code'], str(r)[:400])
        # pip packages and the notebook's install cell
        r = page.evaluate('''() => { const R = PB.R; PB.ui.loadProgram(R.program([R.set('d', R.b('pb_ai_pipeline', { MODEL: 'facebook/detr-resnet-50' }))]));
            const a = PB.ui.fullScript('none'), nb = JSON.parse(PB.ui.notebook());
            PB.ui.loadProgram(PB.AI_SAMPLES[0].build()); const c = PB.ui.fullScript('none');
            return { detr: a.split('\\n')[1], plain: c.split('\\n')[1], cells: nb.cells.filter((x) => x.cell_type === 'code').map((x) => x.source.join('')).slice(0, 2) }; }''')
        check('pip install lists transformers torch pillow (and timm for DETR)', r['plain'].endswith('pip install pandas scikit-learn matplotlib seaborn transformers torch pillow') and r['detr'].endswith('transformers torch pillow timm'), str(r))
        check('the notebook installs transformers first', r['cells'][0] == '%pip install -q -U transformers timm', str(r['cells']))
        # the gallery and the menu of sample projects
        page.evaluate('() => PB.ui.openSampleGallery()'); page.wait_for_selector('.modal .sample-grid')
        g = page.evaluate('''() => ({ samples: Array.from(document.querySelectorAll('.modal [data-sample]')).length, ai: Array.from(document.querySelectorAll('.modal [data-ai-sample]')).map((b) => b.dataset.aiSample), head: (document.querySelector('.modal .sample-group') || {}).textContent })''')
        check('the gallery has the 13 samples and an AI group of 4', g['samples'] == 13 and g['ai'] == ids and 'AI สำเร็จรูป' in (g['head'] or ''), str(g))
        page.evaluate('() => { globalThis.__aiCalls = []; }')
        page.click('.modal [data-ai-sample="ai_llm"]'); page.wait_for_timeout(500)
        r = page.evaluate(RESULT)
        check('an AI sample with a large model waits for ▶ รัน and says how much it downloads', not page.evaluate('PB.ui.running') and not page.evaluate('globalThis.__aiCalls.length') and any('526 MB' in n for n in r['notes']), str(r))
        page.evaluate('() => PB.ui.openSampleGallery()'); page.wait_for_selector('.modal .sample-grid')
        page.click('.modal [data-ai-sample="ai_detect"]'); page.wait_for_timeout(300); page.wait_for_function('!PB.ui.running', timeout=60000)
        r = page.evaluate(RESULT)
        check('an AI sample with a small model runs at once and draws the boxes', not r['errors'] and r['charts'] == ['photo'] and len(r['prints']) == 2, str(r))
        # the photo in the HTML report and the variables panel
        rep = page.evaluate('PB.ui.buildReport()')
        check('the HTML report keeps the photo with its boxes as a PNG', 'data:image/png;base64,' in rep and '<canvas' not in re.sub(r'<style[\s\S]*?</style>', '', rep), str(len(rep)))
        cv = page.evaluate('''() => { const c = document.querySelector('#out-body canvas.photo'); const cs = getComputedStyle(c); return { w: c.width, cssw: parseFloat(cs.width), legend: c.closest('.chart').querySelector('.legend').innerText.replace(/\\n/g, ' '), sub: c.closest('.chart').querySelector('.chart-sub').textContent }; }''')
        check('the photo is drawn at the width of the panel with a legend of what was found', cv['cssw'] <= 640 and 'person × 2' in cv['legend'] and 'sports ball × 1' in cv['legend'] and '800×533 px' in cv['sub'], str(cv))
        tbl = page.evaluate('''() => { const ch = document.querySelector('#out-body canvas.photo').closest('.chart'); ch.querySelector('.chart-head button').click(); return ch.innerText; }''')
        check('the chart\'s table view lists the boxes', 'sports ball' in tbl and 'xmin' in tbl, tbl[:200])
        print('page errors:', errs[:3])
        check('no page errors', not errs, str(errs[:3]))
        b.close()

    # ---------- English ----------
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={'width': 1360, 'height': 860})
        route(page); ai_route(page)
        page.goto(PAGE + '#lang=en'); page.wait_for_function('document.body.classList.contains("ready")', timeout=20000)
        page.evaluate('() => { PB.ai.device = "wasm"; }')
        r = page.evaluate('''() => { const t = PB.makeToolbox(), ai = t.contents.find((c) => c.categorystyle === 'c_ai'); return { name: ai.name, subs: ai.contents.map((c) => c.name), missing: Array.from(PB.i18n.missing) }; }''')
        check('English: the AI category and its groups are translated', r['name'] == 'Ready-made AI' and r['subs'] == ['Image AI', 'LLM Q&A'], str(r))
        res = run_app(page, '''async () => { PB.ui.loadProgram(PB.AI_SAMPLES[1].build(), { run: false }); await PB.ui.run(); }''')
        code = page.evaluate('PB.ui.fullScript("en")')
        miss = page.evaluate('Array.from(PB.i18n.missing)')
        check('English: an AI sample runs, its code and comments are in English, no text is missing a translation', not res['errors'] and 'Find objects in a picture' in code and not re.search(r'[\u0e00-\u0e7f]', code) and not miss, f'{res["errors"]} {miss[:5]}')
        b.close()
    shutil.rmtree(WORK, ignore_errors=True)
    print(f'{sum(ok_all)}/{len(ok_all)} passed')

if __name__ == '__main__':
    main()
