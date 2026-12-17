# ThaiPyBlocks

**รุ่นเผยแพร่ 1.3 · v1.3.0** (แอปเวอร์ชัน 3.11) · ภาษาไทย / English

![ThaiPyBlocks: ต่อบล็อกทางซ้าย ผลลัพธ์แบบ Jupyter ทางขวา](docs/screenshot.png)

แอปเรียนเขียนโปรแกรมวิเคราะห์ข้อมูลด้วยการต่อบล็อก (Blockly) ที่ **ทุกบล็อกคือคำสั่ง Python จริง** (pandas, scikit-learn, matplotlib/seaborn, PyThaiNLP)
เลือกชนิดข้อมูลและงานที่ต้องการ แล้วแอปจะต่อบล็อกให้ครบ **รันในเบราว์เซอร์ได้ทันที ไม่ต้องติดตั้ง Python และไม่ต้องมีเซิร์ฟเวอร์**
จากนั้นแปลโปรแกรมออกมาเป็นโค้ด Python, คำอธิบายภาษาไทย/อังกฤษทีละขั้น, ผังงาน, โน้ตบุ๊ก .ipynb, รายงาน HTML หรือไฟล์ PDF ได้

*ThaiPyBlocks is a block-based Python (pandas / scikit-learn) learning studio in Thai and English. Every block is real Python,
programs run in the browser with no install and no server, and the app exports .py / .ipynb / HTML / PDF.
Time series get trend lines, moving averages, seasonal decomposition and trend + season forecasts, checked against a naive baseline or with TimeSeriesSplit.
Ready-made AI blocks load pretrained image models and small LLMs from Hugging Face with `pipeline()`: classify a picture, find the objects in it,
sort it into labels of your own, or ask an LLM — in the browser with Transformers.js, and as real `transformers` code for Colab.
It opens on a blank start screen: a new program, your own data, a sample project or an exercise, or carry on with the work saved in the browser.
The whole app is one static page, served as-is by GitHub Pages or Vercel. This repository also holds the test suites and two classroom worksheets.*

**เปิดใช้งาน:** <https://chayuton.github.io/thaipyblocks/> (GitHub Pages) · <https://thaipyblocks.vercel.app/> (Vercel) · **ดาวน์โหลด:** [Releases → v1.2.1](https://github.com/chayuton/thaipyblocks/releases/tag/v1.2.1)
· **ใบงาน:** [K-Means](https://chayuton.github.io/thaipyblocks/worksheets/worksheet1_kmeans.pdf) · [Neural Network](https://chayuton.github.io/thaipyblocks/worksheets/worksheet2_neural_network.pdf)

---

## ใช้ทำอะไรได้บ้าง

- **หน้าเริ่มต้น** เปิดแอปแล้วพบพื้นที่ทำงานว่าง พร้อมทางเริ่ม 4 ทาง: **เริ่มงานใหม่** (ต่อบล็อกเองตั้งแต่ต้น) · **ข้อมูล** (อัปโหลดไฟล์ของคุณหรือเลือกชุดข้อมูลตัวอย่าง) ·
  **โครงงานตัวอย่าง** · **แบบฝึกหัด** · งานที่บันทึกไว้ในเบราว์เซอร์กด **ทำต่อจากครั้งก่อน** ได้ ส่วนการรีโหลดหน้าหรือสลับภาษาจะกลับมาที่งานที่เปิดอยู่
- **ตัวช่วยเลือกโมเดล** เลือกทีละขั้น: ชนิดข้อมูล (ตาราง · ข้อความ · อนุกรมเวลา · รูปภาพ) → งาน 14 แบบ → ข้อมูล → ทำความสะอาดและปรับสเกล → วิธีวัดผล
  (แบ่งฝึก/ทดสอบ · cross-validation · GridSearchCV · อนุกรมเวลา: เก็บช่วงท้ายไว้ทดสอบ หรือ TimeSeriesSplit) → โมเดล 24 ตัวของ scikit-learn แล้วกด "สร้างบล็อกและรัน"
- **ตัวช่วยทำความสะอาดข้อมูล** สแกนข้อมูลแล้วเสนอวิธีแก้ทีละเรื่อง: ข้อความที่หมายถึงค่าว่าง ช่องว่างเกิน ตัวพิมพ์ไม่ตรงกัน ชื่อที่สะกดคล้ายกัน
  วันที่หลายรูปแบบ (รวม พ.ศ. และเลขไทย) ตัวเลขที่เก็บเป็นข้อความ แถวซ้ำ ค่าผิดปกติ ค่าว่าง และปรับสเกล (Normalize)
- **อนุกรมเวลาและพยากรณ์แนวโน้ม** (ใหม่ในแอปเวอร์ชัน 3.10) เส้นแนวโน้มด้วย LinearRegression · ค่าเฉลี่ยเคลื่อนที่และ ewm · แยกแนวโน้มและฤดูกาล (decompose
  แบบ additive / multiplicative เท่ากับ statsmodels) · พยากรณ์จากลำดับเวลา + เดือน / ไตรมาส / วันในสัปดาห์ เทียบกับค่าพยากรณ์แบบง่าย (seasonal naive)
  แล้วทายช่วงถัดไปด้วย make_future + reindex · ตรวจไขว้ตามเวลาด้วย TimeSeriesSplit · ไฟล์ที่อัปโหลดตั้งความถี่และฤดูกาลให้จากระยะห่างของวันที่
- **AI สำเร็จรูป: โมเดลภาพและ LLM** (ใหม่ในแอปเวอร์ชัน 3.11) หมวดบล็อกที่โหลดโมเดลที่ฝึกมาแล้วจาก Hugging Face ด้วย `pipeline()` ของไลบรารี transformers:
  **จำแนกภาพ** (MobileNetV2 · ViT) ได้ตาราง label + score · **หาวัตถุในภาพ** (YOLOS-tiny · DETR) พร้อมวาดกรอบทับรูป ·
  **จำแนกตามหมวดที่ตั้งเอง** (CLIP แบบ zero-shot ไม่ต้องฝึกโมเดล) · **ถาม LLM** (SmolLM2-135M · Qwen2.5-0.5B และ Qwen3-0.6B ที่ตอบภาษาไทยได้) ·
  เปิดรูปตัวอย่าง รูปที่อัปโหลด หรือลิงก์รูปด้วย `load_image()` · ในเบราว์เซอร์รันด้วย [Transformers.js](https://huggingface.co/docs/transformers.js)
  (โมเดลเดียวกันในรูปแบบ ONNX · LLM ใช้การ์ดจอผ่าน WebGPU เมื่อเบราว์เซอร์รองรับ) ดาวน์โหลดโมเดลครั้งแรกครั้งเดียวแล้วเก็บในแคชของเบราว์เซอร์ ·
  โค้ด Python ที่ส่งออกรันใน Colab ได้ทันที · ผลของโมเดลเป็นตาราง pandas จึงต่อกับบล็อกกรอง นับ และกราฟเดิมได้ เช่น ส่งชื่อสิ่งที่เห็นในรูปไปถาม LLM ต่อ
- **บล็อก 135 ชนิด + บล็อก Python มาตรฐาน** ใน 38 หมวด ทุกบล็อกแสดงคำสั่ง Python บนตัวบล็อก · เลือกตาราง คอลัมน์ และค่าในคอลัมน์จากข้อมูลได้โดยไม่ต้องพิมพ์
- **ข้อความภาษาไทย** ตัดคำแบบ PyThaiNLP (newmm, longest, mm, พยางค์, TCC) ตัดคำหยุด นับคำ TF-IDF จำแนกและจัดกลุ่มข้อความ
- **รันแบบโน้ตบุ๊ก Jupyter** ตาราง ค่าตัววัด และกราฟเรียงลงมา · รันทีละขั้นพร้อมไฮไลต์บล็อก · ข้อผิดพลาดเป็นภาษาไทยพร้อมวิธีแก้ · แท็บตัวแปร
- **แปลและส่งออก** โค้ด Python (คอมเมนต์ไทย/อังกฤษ) · คำอธิบายทีละขั้น · ผังงาน · ชุดโค้ด .zip (.py + .ipynb สำหรับ Colab + รายงาน) ·
  รายงาน HTML ไฟล์เดียว · PDF ขนาด A4 (ค้นหาและคัดลอกข้อความไทยได้) · ไฟล์โครงงาน .json · ตาราง CSV
- **ข้อมูล** ชุดตัวอย่างในตัว 10 ชุด (iris, penguins, titanic, tips, mpg, flights, รีวิวภาษาไทย, digits, สมาชิกร้านกาแฟ, คำสั่งซื้อออนไลน์)
  และอัปโหลดไฟล์ CSV / TSV / Excel / JSON ภาษาไทย UTF-8 หรือ TIS-620 ได้ — ไฟล์อยู่ในเบราว์เซอร์ของผู้ใช้เท่านั้น ไม่ถูกส่งไปที่ใด
- **ใช้สอนในห้องเรียน** โครงงานตัวอย่าง 13 โครงงาน และตัวอย่าง AI สำเร็จรูปอีก 4 โครงงาน · แบบฝึกหัด 28 ข้อ 4 ระดับ (ระดับ 4: อนุกรมเวลาและการพยากรณ์แนวโน้ม) ตรวจคำตอบอัตโนมัติ มีคำใบ้และเฉลย · ใบงานพิมพ์แจก 2 ชุด (หัวข้อถัดไป)
- **สองภาษา** ปุ่ม EN / ไทย มุมขวาบน หรือส่งลิงก์ที่ลงท้ายด้วย `#lang=en` · ใช้ได้ทั้งคอมพิวเตอร์ แท็บเล็ต และมือถือ

---

## ใบงาน (โฟลเดอร์ `worksheets/`)

ใบงาน 2 กิจกรรมให้นักศึกษาต่อบล็อกเอง แบ่งข้อมูลเป็นชุดฝึก (train) กับชุดทดสอบ (test) แล้วตรวจโมเดลกับข้อมูลที่โมเดลไม่เคยเห็น
ข้อมูลทั้งสองชุดเป็นข้อมูลสมมติที่สร้างขึ้นเพื่อการสอน

| ไฟล์ | ใช้ทำอะไร |
| --- | --- |
| [ใบงานที่ 1 K-Means](https://chayuton.github.io/thaipyblocks/worksheets/worksheet1_kmeans.pdf) (A4 6 หน้า) | จัดกลุ่มลูกค้าห้าง 200 คน: หาจำนวนกลุ่มด้วยกราฟ elbow วัด Silhouette กับชุดทดสอบ จัดกลุ่มลูกค้าใหม่ |
| [ใบงานที่ 2 Neural Network](https://chayuton.github.io/thaipyblocks/worksheets/worksheet2_neural_network.pdf) (A4 5 หน้า) | ทำนายการงอกของเมล็ดจากอุณหภูมิและความชื้น: เทียบ LogisticRegression กับ MLPClassifier |
| [ข้อมูล mall_customers.csv](https://chayuton.github.io/thaipyblocks/worksheets/mall_customers.csv) · [seed_germination.csv](https://chayuton.github.io/thaipyblocks/worksheets/seed_germination.csv) | ให้นักศึกษาดาวน์โหลด แล้วอัปโหลดในแอป (ปุ่ม "ข้อมูลของฉัน") |

รายละเอียดอยู่ใน [worksheets/README.md](worksheets/README.md) · ลิงก์ในตารางใช้ได้เมื่อเปิด GitHub Pages แล้ว
(ถ้าติดตั้งใน repo ของตัวเอง ให้เปลี่ยน `chayuton` เป็นชื่อผู้ใช้ของคุณ) · บน Vercel ไฟล์เดียวกันอยู่ที่ `https://thaipyblocks.vercel.app/worksheets/<ชื่อไฟล์>`
เฉลยสำหรับผู้สอน (ไฟล์ PDF เฉลย ไฟล์เฉลยบล็อก และสคริปต์ที่สร้างใบงานกับเฉลย) เก็บแยกไว้กับผู้สอน ไม่ได้เผยแพร่ใน repo นี้

---

## ติดตั้งบน GitHub Pages ของตัวเอง (ไม่ต้อง build)

แอปที่ build แล้วคือ `index.html` ที่รากของ repo GitHub Pages เปิดไฟล์นี้ได้ทันที ไม่ต้องตั้ง GitHub Actions และไม่ต้องติดตั้งโปรแกรมใดในเครื่อง

### แบบที่ 1: Fork (ง่ายที่สุด) · แอปอยู่ที่ `https://<ชื่อผู้ใช้>.github.io/thaipyblocks/`

1. เปิด <https://github.com/chayuton/thaipyblocks> แล้วกด **Fork** → **Create fork**
2. ใน repo ที่ fork มา ไปที่ **Settings → Pages → Build and deployment → Source: Deploy from a branch** เลือก Branch `main` และโฟลเดอร์ `/ (root)` แล้วกด **Save**
3. รอ 1–2 นาที ลิงก์ของแอปจะแสดงที่ด้านบนของหน้า Pages

### แบบที่ 2: repo ใหม่จากไฟล์ zip (อัปโหลดผ่านหน้าเว็บ)

1. ดาวน์โหลด `thaipyblocks-v1.2.1.zip` จาก [Releases](https://github.com/chayuton/thaipyblocks/releases/tag/v1.2.1) แล้วแตกไฟล์ จะได้โฟลเดอร์ `thaipyblocks`
2. ที่ github.com กด **New** (หรือ **+ → New repository**) ตั้งชื่อ เช่น `thaipyblocks` เลือก **Public** แล้วกด **Create repository**
3. หน้าเว็บของ GitHub อัปโหลดได้ครั้งละไม่เกิน 100 ไฟล์ ชุดนี้มีประมาณ 109 ไฟล์ จึงอัปโหลด 2 รอบ
   (ลิงก์ **uploading an existing file** หรือ **Add file → Upload files**) ใช้ Chrome, Edge หรือ Firefox
   - **รอบที่ 1** เปิดโฟลเดอร์ `thaipyblocks` เลือกทุกอย่าง **ยกเว้นโฟลเดอร์ `test`** ลากไปวางในหน้า repo แล้วกด **Commit changes**
   - **รอบที่ 2** ลากโฟลเดอร์ `test` ไปวาง แล้วกด **Commit changes** (ถ้าไม่ต้องการชุดทดสอบ ข้ามรอบนี้ได้ แอปทำงานครบโดยไม่ต้องมี `test`)
   - ไฟล์ที่ชื่อขึ้นต้นด้วยจุด (`.nojekyll`, `.gitignore`, `.gitattributes`) ถูกซ่อนใน macOS กด ⌘⇧. ใน Finder เพื่อให้แสดงก่อนเลือก
4. เปิด GitHub Pages ตามขั้นที่ 2 ของแบบที่ 1 (repo ชื่อ `<ชื่อผู้ใช้>.github.io` จะได้ลิงก์ `https://<ชื่อผู้ใช้>.github.io/`)

repo แบบ Private ใช้ GitHub Pages ได้เฉพาะบัญชี Pro, Team หรือ Enterprise

### แบบที่ 3: ใช้ git (command line)

สร้าง repo เปล่าที่ github.com ก่อน (ไม่ต้องติ๊ก Add a README) แล้ว

```bash
git clone https://github.com/chayuton/thaipyblocks.git
cd thaipyblocks
git remote set-url origin https://github.com/<ชื่อผู้ใช้>/<ชื่อ-repo>.git
git push -u origin main
```

แล้วเปิด Pages ตามขั้นที่ 2 ของแบบที่ 1 (ใช้ GitHub Desktop ก็ได้: File → Clone repository แล้ว Publish ไปยัง repo ของตัวเอง)

### แบบที่ 4: เพิ่มในเว็บหรือ repo ที่มีอยู่แล้ว · แอปอยู่ที่ `…/thaipyblocks/`

- ลาก **ทั้งโฟลเดอร์** `thaipyblocks` (จาก zip) ลงหน้า repo แล้ว Commit · ถ้า repo เปิด Pages แบบ Deploy from a branch อยู่แล้ว
  เปิด `https://<ชื่อผู้ใช้>.github.io/<ชื่อ-repo>/thaipyblocks/` ได้ทันที ไม่กระทบไฟล์อื่นของ repo
- ถ้า Pages ใช้โฟลเดอร์ `/docs` ให้วางไว้ที่ `docs/thaipyblocks/`
- ถ้าเว็บ build ด้วย GitHub Actions (Hugo, Jekyll, Astro, Next.js ฯลฯ) คัดลอกเฉพาะ `index.html` ไปไว้ในโฟลเดอร์ไฟล์ static ของเว็บ
  เช่น `static/thaipyblocks/index.html` หรือ `public/thaipyblocks/index.html` (ไฟล์เดียวพอ ใบงานคัดลอกโฟลเดอร์ `worksheets` ไปด้วยถ้าต้องการ)
- เปลี่ยนชื่อโฟลเดอร์ได้ ลิงก์จะเปลี่ยนตามชื่อโฟลเดอร์ ไม่มีไฟล์ใดอ้างชื่อนี้

### ให้คนค้นเจอ repo (ไม่บังคับ)

หน้า repo → ไอคอนเฟืองของ **About**
- Description: `ThaiPyBlocks — ต่อบล็อกเรียน Python ภาษาไทย / English ทุกบล็อกคือโค้ด pandas / scikit-learn จริง รันในเบราว์เซอร์`
- Website: ลิงก์ของแอป (GitHub Pages หรือ Vercel)
- Topics: `python` `blockly` `pandas` `scikit-learn` `machine-learning` `data-science` `data-cleaning` `education` `thai` `pythainlp`

---

## ติดตั้งบน Vercel (ไม่ต้อง build) · แอปอยู่ที่ `https://<ชื่อโปรเจกต์>.vercel.app/`

repo นี้มี `vercel.json` ที่ตั้งให้ Vercel ส่งไฟล์จากรากของ repo ตามเดิม (Framework Preset: Other · ไม่ติดตั้งแพ็กเกจ · ไม่ build)
Vercel จึงไม่ตรวจว่าเป็นโปรเจกต์ Python จาก `requirements.txt` (ไฟล์นั้นใช้กับชุดทดสอบเท่านั้น)

1. นำ repo ขึ้น GitHub ของตัวเองก่อน (แบบที่ 1, 2 หรือ 3 ด้านบน ไม่ต้องเปิด GitHub Pages ก็ได้)
2. เปิด <https://vercel.com/new> เข้าสู่ระบบด้วยบัญชี GitHub แล้วกด **Import** ที่ repo นั้น (ครั้งแรกให้ติดตั้ง Vercel app บน GitHub และเลือก repo ที่ให้เข้าถึง)
3. ตั้งชื่อโปรเจกต์ (เช่น `thaipyblocks`) · Framework Preset: **Other** · ไม่ต้องใส่ Build Command หรือ Environment Variables แล้วกด **Deploy**
4. ประมาณ 1 นาทีจะได้ลิงก์ของแอป (ถ้าชื่อ `<ชื่อโปรเจกต์>.vercel.app` มีผู้ใช้แล้ว Vercel จะตั้งชื่ออื่นให้ ดูได้ที่ **Settings → Domains**)

- หลังจากนั้นทุกครั้งที่ push ขึ้น `main` Vercel จะ deploy ใหม่เอง · branch อื่นและ Pull Request ได้ลิงก์ Preview แยกไว้ตรวจก่อน
- ถ้าโปรเจกต์ใช้ **Standard Protection** (ดูที่ **Settings → Deployment Protection**) ลิงก์ Production เปิดได้ทุกคน
  ส่วนลิงก์ Preview และลิงก์เฉพาะของแต่ละ deployment ต้องเข้าสู่ระบบ Vercel ก่อน จึงควรแจกนักศึกษาเฉพาะลิงก์ Production
- ถ้านำไปเฉพาะบางไฟล์โดยไม่มี `vercel.json` ให้ตั้ง Framework Preset เป็น **Other** เองที่ **Settings → Build and Deployment**
  (ถ้า Vercel เลือก Python ให้เอง deploy จะล้มด้วยข้อความ `PYTHON_ENTRYPOINT_NOT_FOUND`)
- ใช้ GitHub Pages กับ Vercel พร้อมกันได้ ทั้งสองแห่งส่งไฟล์ชุดเดียวกันจาก branch `main`
  (แต่งานที่บันทึกไว้ในเบราว์เซอร์แยกกันตามลิงก์ ดู "ข้อจำกัดที่ควรรู้")

---

## เปิดใช้โดยไม่ผ่าน GitHub

ดับเบิลคลิก `index.html` เพื่อเปิดในเบราว์เซอร์ได้เลย ทุกฟังก์ชันทำงานเหมือนบนเว็บ รวมถึงการดาวน์โหลดไฟล์

## สิ่งที่ต้องมี

- เบราว์เซอร์รุ่นใหม่: Chrome, Edge, Firefox หรือ Safari บนคอมพิวเตอร์ แท็บเล็ต หรือมือถือ
- อินเทอร์เน็ตตอนเปิดหน้า แอปโหลด Blockly 13.3.0 จาก `cdn.jsdelivr.net` · ตัวอ่าน Excel (SheetJS 0.18.5) จาก `cdnjs.cloudflare.com`
  เมื่ออัปโหลดไฟล์ .xlsx · ฟอนต์จาก Google Fonts (ถ้าโหลดไม่ได้จะใช้ฟอนต์ของเครื่องแทน)
- บล็อก **AI สำเร็จรูป** โหลด Transformers.js 4.3.2 (และ ONNX Runtime Web) จาก `cdn.jsdelivr.net` เมื่อรันบล็อก AI ครั้งแรก และดาวน์โหลดโมเดลจาก
  `huggingface.co` (ขนาดอยู่ในเมนูโมเดล: โมเดลภาพ 10–154 MB · LLM ประมาณ 120–620 MB) ครั้งต่อไปเปิดจากแคชของเบราว์เซอร์ ·
  LLM ทำงานเร็วที่สุดบน Chrome / Edge ที่มี WebGPU (ไม่มีก็รันบน CPU ได้แต่ช้ากว่า) · ถ้าเครือข่ายปิด `huggingface.co` บล็อกกลุ่มนี้จะแจ้งให้ตรวจการเชื่อมต่อ
  ถ้าเครือข่ายของสถานศึกษาปิดกั้น `cdn.jsdelivr.net` แอปจะเปิดไม่ขึ้น ให้ขอผู้ดูแลเครือข่ายเปิดโดเมนนี้
- ไม่ต้องติดตั้ง Python และไม่ต้องมีเซิร์ฟเวอร์ · โค้ดที่ส่งออกรันใน Google Colab, Jupyter หรือ VS Code
  ด้วย `pip install pandas scikit-learn matplotlib seaborn` (และ `pythainlp` เมื่อโปรแกรมตัดคำไทย · `transformers torch pillow` เมื่อใช้บล็อก AI สำเร็จรูป)

---

## ชุดทดสอบ (โฟลเดอร์ `test/`)

ชุดทดสอบตรวจว่าผลที่แอปคำนวณในเบราว์เซอร์ **ตรงกับ Python จริง** (pandas 3.0.2, scikit-learn 1.8.0, PyThaiNLP 5.3.8)
และทุกหน้าจอทำงานได้ใน Chromium ไม่จำเป็นต่อการใช้งานแอป ใช้เมื่อแก้ซอร์สโค้ดแล้วต้องการตรวจว่าไม่มีอะไรเสีย

**ติดตั้งครั้งแรก** (Python 3.12 ขึ้นไป · Node.js 22 ขึ้นไป · `qpdf` และ `pdftoppm` สำหรับ pdf_test:
`sudo apt install qpdf poppler-utils` หรือ `brew install qpdf poppler`)

```bash
python3 -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python3 -m playwright install chromium
(cd vendor && npm ci)        # Blockly, SheetJS และฟอนต์ที่เบราว์เซอร์ทดสอบใช้แทนการโหลดจาก CDN
```

**รันทุกชุด** (ใช้เวลาประมาณ 10 นาที บนเครื่อง 2 คอร์ หยุดทันทีที่ชุดใดไม่ผ่าน และแสดงบรรทัดท้ายของ log)

```bash
sh test/run_all.sh
```

หรือรันทีละชุด เช่น `python3 build.py && python3 test/ux_test.py` · ชุดที่เปิดเบราว์เซอร์ใช้ `dist/test.html` ที่ `build.py` สร้าง
ยกเว้น `pages_test.py` ที่เปิด `index.html` ผ่านเว็บเซิร์ฟเวอร์แบบเดียวกับ GitHub Pages

| ชุดทดสอบ (`test/`) | ตรวจอะไร | ผลก่อนเผยแพร่ |
| --- | --- | --- |
| `i18n_tool.py check` | ข้อความไทยทุกข้อความบนหน้าจอผ่าน `TR()` และมีคำแปลภาษาอังกฤษ | 2,029 ข้อความ · ขาด 0 |
| `ui_smoke.py` | โครงงานตัวอย่างทุกโครงงานรันในเบราว์เซอร์ | 13/13 |
| `py_check.py` | โค้ด Python ที่แอปสร้างจากโครงงานตัวอย่างรันใน CPython ได้ค่าตัววัดเท่ากับในแอป | 13/13 |
| `upload_test.py` | อ่านไฟล์ใน `test/files` (CSV, ตัวคั่น `;`, TIS-620, Excel, ข้อความ, อนุกรมเวลา, ภาพ) แล้วรันโปรแกรมจากไฟล์ เทียบกับ Python | 23/23 |
| `wizard_modes.py` | ตัวช่วยเลือกโมเดลแบบ cross-validation, GridSearchCV และตัวเลือกทำความสะอาด เทียบกับ Python | 15/15 |
| `exercises_test.py` | แบบฝึกหัด: โจทย์เริ่มต้นไม่ผ่าน เฉลยผ่าน และโค้ดของเฉลยรันใน Python | 28/28 |
| `clean_test.py` | ตัวช่วยทำความสะอาดข้อมูลและบล็อกหมวดทำความสะอาด: ทุกบรรทัดที่พิมพ์ตรงกับ pandas | 24 โปรแกรม: ตรงทุกบรรทัด ยกเว้น 3 บรรทัดที่ต่างเฉพาะเศษทศนิยมระดับ 1e-16 และตาราง SVR ของ mpg ที่ต่างที่ทศนิยมตำแหน่งที่ 6 บนเครื่องที่ใช้ตรวจรุ่น 1.2.0 และ 1.2.1 (ต่างแบบเดียวกันตั้งแต่ก่อนแก้ไขรุ่น 1.2.0) |
| `report_test.py` | รายงาน HTML และชุดโค้ด .zip ของโครงงานตัวอย่าง | ผ่าน |
| `pdf_test.py` | ส่งออก PDF: หน้า A4 ถูกต้อง ค้นหาข้อความไทยได้ ธีมมืด จอมือถือ เบราว์เซอร์รุ่นเก่า | 47/47 |
| `ux_test.py` | ใช้งานจริง: ดาวน์โหลด แก้บล็อก undo ลากบล็อก รันทีละขั้น ตัวช่วยผ่านการคลิก ข้อผิดพลาดภาษาไทย | 52/52 |
| `start_test.py` | หน้าเริ่มต้น: ทุกทางเริ่มผ่านการคลิกจริง · ทำต่อจากครั้งก่อน · รีโหลด/สลับภาษากลับมาที่งานเดิม แท็บใหม่เริ่มที่หน้าว่าง · การเปิดแอปไม่เขียนทับงานที่บันทึกไว้ · มือถือ · ภาษาอังกฤษ · ความคมชัดของสีทั้งธีมสว่างและมืด | 35/35 |
| `columns_test.py` | รู้คอลัมน์ของทุกตารางก่อนรัน และตัวเลือกตาราง/คอลัมน์ในบล็อก | 92/92 |
| `lang_test.py` | หน้าจอภาษาอังกฤษไม่มีภาษาไทยหลงเหลือ (ยกเว้นข้อมูล) และสลับภาษาได้ | 42/42 |
| `v38_test.py` | ความสามารถของเวอร์ชัน 3.8: SelectKBest ชื่อสะกดคล้ายกัน วันที่หลายรูปแบบ ตัวตัดคำไทย ตัวเลือกค่า | 21/21 |
| `trend_test.py` | ความสามารถของเวอร์ชัน 3.10: บล็อกอนุกรมเวลาทุกตัวและตัวช่วยเลือกโมเดล 16 แบบ (flights และไฟล์รายเดือน/รายไตรมาส/รายวัน) พิมพ์ผลตรงกับ CPython · ข้อผิดพลาดตรงกับ Python · rolling / ewm / decompose / make_future / seasonal_naive / TimeSeriesSplit เทียบ pandas, scikit-learn และ statsmodels บนข้อมูลสุ่มกว่า 1,000 ชุด · ตัวช่วยผ่านการคลิก · กราฟแยกส่วนประกอบ · แบบฝึกหัดระดับ 4 · ภาษาอังกฤษ | 43/43 |
| `ai_test.py` | ความสามารถของเวอร์ชัน 3.11 (AI สำเร็จรูป) โดยไม่ดาวน์โหลดโมเดล: Transformers.js ตัวแทนในเบราว์เซอร์ และแพ็กเกจ `transformers` ตัวแทนใน CPython ให้คำตอบชุดเดียวกัน · ตัวอย่าง AI ทั้ง 4 โครงงานและโปรแกรมที่ใช้ทุกบล็อกพิมพ์ผลตรงกับ CPython ทุกบรรทัด · โหลดโมเดลครั้งเดียวต่อหน้า · ปุ่มหยุดระหว่างรอโมเดล · LLM ไม่เกิน 2 ตัวในหน่วยความจำ · WebGPU → WebAssembly · ข้อผิดพลาดภาษาไทย · ตัวเลือกรูป · ไฟล์ .zip / โน้ตบุ๊ก / รายงาน HTML · ภาษาอังกฤษ | 76/76 |
| `thai_check.py` | ตัดคำไทย 5 แบบ เทียบกับ PyThaiNLP 5.3.8 | 3,232 ข้อความ × 5 แบบ · ต่าง 0 |
| `engine_cases.js` + `sk_ref.py` | โมเดลและตัววัดผลเทียบกับ scikit-learn ทีละค่า | 21 ชุด · ต่าง 2 ค่าที่ทราบอยู่แล้ว ¹ |
| `search_cases.js` + `search_ref.py` | GridSearchCV และ cross-validation เทียบกับ scikit-learn | 11 ชุด · ต่าง 0 |
| `pages_test.py` | เปิดแอปแบบเดียวกับ GitHub Pages (โฟลเดอร์ `/thaipyblocks/` และรากของเว็บ) แล้วใช้ทุกฟังก์ชัน: หน้าเริ่มต้น · โครงงานตัวอย่าง · โปรแกรมจากตัวช่วยเลือกโมเดล 144 แบบ · ตัวช่วยทำความสะอาด · แบบฝึกหัด · อัปโหลดไฟล์ผ่านหน้าต่างเลือกไฟล์ · ดาวน์โหลด PDF / HTML / .zip / โครงงาน · แท็บแปลคำสั่งและตัวแปร · สลับภาษา · จอมือถือ · เปิดจากไฟล์ในเครื่อง | 39/39 |

¹ `coef_` ของ LogisticRegression ต่างที่ทศนิยมตำแหน่งที่ 3 และ `feature_importances_` ของ GradientBoostingClassifier ต่างที่ทศนิยมตำแหน่งที่ 3
บนเครื่องที่มีชุดคำสั่ง AVX-512 · `run_all.sh` ยอมรับ 2 ค่านี้และแสดงไว้ทุกครั้ง

---

## แก้ไขซอร์สโค้ด

แก้ไฟล์ใน `src/` แล้วรัน (ใช้แค่ Python 3 มาตรฐาน ไม่ต้องติดตั้งแพ็กเกจ)

```bash
python3 build.py      # เขียน index.html ใหม่ (และ dist/ สำหรับทดสอบ ซึ่ง git ไม่เก็บ)
```

แล้ว commit ทั้ง `src/` และ `index.html` · GitHub Pages และ Vercel เปิด `index.html` ตรง ๆ ไม่ได้ build จาก `src/` จึงต้อง commit ไฟล์ที่ build ใหม่ทุกครั้ง
(อย่าแก้ `index.html` ด้วยมือ เพราะจะถูกเขียนทับเมื่อ build ครั้งต่อไป) · ก่อน commit ควรรัน `sh test/run_all.sh`

| ไฟล์ / โฟลเดอร์ | คืออะไร |
| --- | --- |
| `index.html` | แอปที่ build แล้ว (ไฟล์เดียว ประมาณ 2.0 MB) เป็นไฟล์ที่ GitHub Pages และ Vercel เปิด |
| `build.py` | รวม `src/` เป็น `index.html` |
| `src/index.html`, `src/ui/styles.css` | โครงหน้า ธีมสว่าง/มืด และ layout คอมพิวเตอร์/มือถือ |
| `src/engine/` | เครื่องคำนวณ JavaScript ที่ให้ผลเหมือน pandas / scikit-learn / NumPy (รวมอนุกรมเวลา `timeseries.js`) และตัดคำไทยแบบ PyThaiNLP |
| `src/blocks/` | บล็อกทั้งหมด ตัวรันบล็อก ตัวสร้างโค้ด Python และคำอธิบายทีละขั้น (`b_ai.js`: AI สำเร็จรูป ที่รันด้วย Transformers.js) |
| `src/ui/` | หน้าจอ: หน้าเริ่มต้น ตัวช่วยเลือกโมเดลและทำความสะอาดข้อมูล แบบฝึกหัด รายงาน PDF การเลือกคอลัมน์ ภาษา |
| `src/data.js`, `src/thai_dict.js` | ชุดข้อมูลตัวอย่าง และพจนานุกรม/คำหยุด/พยางค์ภาษาไทย (ไฟล์ที่สร้างอัตโนมัติ) |
| `src/i18n_en.js` | คำแปลภาษาอังกฤษของทุกข้อความบนหน้าจอ |
| `data/` | ชุดข้อมูลตัวอย่างเป็น CSV และสคริปต์ที่สร้าง `src/data.js` (`prep.py`) และ `src/thai_dict.js` (`thai_dict.py` ต้องมี pythainlp) |
| `test/` | ชุดทดสอบ (หัวข้อด้านบน) · `test/files/` ไฟล์ตัวอย่างสำหรับทดสอบการอัปโหลด · `test/shots.py` ถ่ายภาพหน้าจอ |
| `worksheets/` | ใบงาน K-Means / Neural Network สำหรับนักศึกษา: PDF ข้อมูล CSV และสคริปต์สร้างข้อมูล |
| `vendor/package.json`, `vendor/package-lock.json` | รุ่นของ Blockly, SheetJS และฟอนต์ที่ชุดทดสอบใช้ (`npm ci`) |
| `requirements.txt` | แพ็กเกจ Python รุ่นที่ใช้ตรวจผล (สำหรับชุดทดสอบเท่านั้น) |
| `docs/screenshot.png` | ภาพหน้าจอใน README (`python3 test/shots.py docs readme` สร้างใหม่) |
| `.nojekyll` | ให้ GitHub Pages ส่งไฟล์ตามเดิมโดยไม่ผ่าน Jekyll |
| `vercel.json` | ให้ Vercel ส่งไฟล์จากรากของ repo ตามเดิม (Framework Preset: Other · ไม่ติดตั้งแพ็กเกจ · ไม่ build) |

## ข้อจำกัดที่ควรรู้

- **แท็บ "แปลคำสั่ง" → "ภาษาอื่น"** (ให้ Claude แปลโปรแกรมเป็น R, JavaScript, Julia, SQL ฯลฯ) ใช้ได้เฉพาะเมื่อเปิดแอปภายใน Claude
  บนหน้าเว็บนี้แอปจะแจ้งไว้ ส่วนมุมมอง "ทีละขั้น" และ "ผังงาน" ใช้ได้ตามปกติ
- คำนวณในเบราว์เซอร์ จึงเหมาะกับข้อมูลหลักพันถึงหลักหมื่นแถว (GridSearchCV กับข้อมูลภาพใช้เวลาหลายวินาที) · ฝึก deep learning เองไม่ได้
  (ใช้ MLPClassifier / MLPRegressor แทน) แต่ใช้โมเดลที่ฝึกมาแล้วได้ในหมวด AI สำเร็จรูป
- **AI สำเร็จรูป** ต้องต่ออินเทอร์เน็ตในการรันครั้งแรกของแต่ละโมเดล · LLM ขนาดเล็กตอบผิด แต่งเรื่อง หรือพูดวนซ้ำได้ ควรให้นักเรียนตรวจคำตอบเสมอ ·
  บน CPU LLM ตอบช้า (โครงงานตัวอย่าง LLM ใช้เวลาประมาณ 1.5–3 นาที) ·
  ในเบราว์เซอร์ใช้น้ำหนักโมเดลแบบ 8 บิต (MobileNetV2 ใช้ 32 บิต · LLM บน WebGPU ใช้ 4 บิต) คะแนน score และคำตอบของ LLM จึงอาจต่างจาก Python ที่ใช้น้ำหนักเต็มเล็กน้อย ·
  รูปจากลิงก์ของเว็บอื่นเปิดได้เฉพาะเว็บที่อนุญาต (CORS) ถ้าเปิดไม่ได้ให้ดาวน์โหลดรูปแล้วอัปโหลดแทน ·
  ถ้า LLM ตอบเป็นตัวอักษรแปลก ๆ บนการ์ดจอบางรุ่น ให้เปิดแอปด้วยลิงก์ที่ลงท้ายด้วย `#ai=cpu` เพื่อรัน LLM บน CPU แทน
- ไฟล์ที่อัปโหลดอยู่ในเบราว์เซอร์ของผู้ใช้เท่านั้น ต้องอัปโหลดใหม่เมื่อเปิดหน้าใหม่ · บล็อก ชื่อคอลัมน์ และความคืบหน้าแบบฝึกหัดถูกจำไว้ในเบราว์เซอร์ของเครื่องนั้น
  (เปิดแอปครั้งใหม่จะเริ่มที่หน้าเริ่มต้น กด "ทำต่อจากครั้งก่อน" เพื่อเปิดงานล่าสุด) · สิ่งที่จำไว้แยกตามเว็บที่เปิด งานที่ทำบน GitHub Pages
  จะไม่ตามไปที่ลิงก์ Vercel และกลับกัน จึงควรให้นักศึกษาใช้ลิงก์เดียวตลอด
- ถ้านำหน้าเว็บไปฝังใน iframe ของเว็บอื่น ปุ่มดาวน์โหลดจะถูกซ่อน
- ตัวเลขที่ได้ตรงกับ pandas 3.0, scikit-learn 1.8 และ PyThaiNLP 5.3.8 · Python บนเครื่องอื่นอาจต่างเล็กน้อยที่ทศนิยมหลักท้าย ๆ

## เครดิตและสัญญาอนุญาต

- [Blockly](https://github.com/google/blockly) 13.3.0 และ [SheetJS](https://sheetjs.com) 0.18.5 (Apache-2.0) โหลดจาก CDN ตอนเปิดหน้า ·
  [Transformers.js](https://github.com/huggingface/transformers.js) 4.3.2 (Apache-2.0) และ ONNX Runtime Web (MIT) โหลดจาก CDN เมื่อรันบล็อก AI ·
  โมเดล AI ดาวน์โหลดจาก Hugging Face โดยตรง แต่ละโมเดลอยู่ภายใต้สัญญาอนุญาตในหน้าโมเดลของตัวเอง · รูปตัวอย่างจากชุด Xenova/transformers.js-docs ·
  ฟอนต์ IBM Plex Sans Thai, IBM Plex Mono และ Chakra Petch (SIL Open Font License) จาก Google Fonts
- ตัวตัดคำไทยพอร์ตจาก [PyThaiNLP](https://github.com/PyThaiNLP/pythainlp) 5.3.8 (Apache-2.0) · บางส่วนของเครื่องคำนวณพอร์ตหรือทำตามขั้นตอนของ
  scikit-learn, LIBSVM, NumPy, pandas และ difflib ของ Python · รายละเอียดและข้อความสัญญาอนุญาตอยู่ใน [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- ชุดข้อมูล iris, penguins, titanic, tips, mpg, flights จาก [seaborn-data](https://github.com/mwaskom/seaborn-data) · digits จาก UCI Optical Recognition
  of Handwritten Digits (ผ่าน scikit-learn) · รีวิวภาษาไทย สมาชิกร้านกาแฟ คำสั่งซื้อออนไลน์ และข้อมูลของใบงาน เป็นข้อมูลสมมติที่สร้างขึ้นสำหรับโครงการนี้
- **สัญญาอนุญาตของ ThaiPyBlocks:** โค้ดในชุดนี้เป็นลิขสิทธิ์ของผู้พัฒนา ถ้าต้องการเปิดให้ผู้อื่นนำไปใช้และแก้ต่อ ให้เพิ่มไฟล์ `LICENSE` ที่ราก repo
  (หน้า repo → **Add file → Create new file** → พิมพ์ชื่อ `LICENSE` → **Choose a license template** เช่น MIT หรือ Apache-2.0)

ประวัติการเปลี่ยนแปลงอยู่ใน [CHANGELOG.md](CHANGELOG.md)
