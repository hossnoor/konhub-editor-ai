#!/bin/bash
# Konhub Editor AI — تجهيز الأدوات (مرة وحدة بكل جلسة/جهاز، والباقي يتخطّى نفسه)
#   bash setup.sh            ← يفحص ويثبّت الناقص بصمت ويطبع سطر حالة
# يكتب ~/.konhub-editor-ai/env  (CHROME_PATH · WHISPER_BIN · WHISPER_MODEL · NODE_PATH)
set -u
H="$HOME/.konhub-editor-ai"; mkdir -p "$H"
HERE="$(cd "$(dirname "$0")" && pwd)"; ENGINE="$HERE/../engine"
PY=python3; command -v python3 >/dev/null || PY=python
PIPF="--break-system-packages -q"
ok(){ echo "✅ $1"; }; bad(){ echo "⚠️  $1"; }

command -v ffmpeg >/dev/null || { (sudo apt-get install -y -qq ffmpeg || brew install ffmpeg) >/dev/null 2>&1; }
# ⛔ MP4Box (gpac): بدونه رسائل أبل وDolby Vision ما ترجع للناتج ← الفيديو يطلع أسطع بالجوال
command -v MP4Box >/dev/null || { (apt-get install -y -qq gpac || sudo apt-get install -y -qq gpac || (apt-get update -qq && apt-get install -y -qq gpac) || brew install gpac) >/dev/null 2>&1; }
command -v MP4Box >/dev/null && echo "✅ MP4Box (بيانات الآيفون)" || echo "⚠️ MP4Box ناقص — ثبّت gpac قبل الرندر"
command -v ffmpeg >/dev/null && ok ffmpeg || bad "ffmpeg ناقص"
ffmpeg -hide_banner -filters 2>/dev/null | grep -q zscale && ok "zscale (HDR)" || bad "ffmpeg بلا zscale — فيديو HDR يحتاجه"

# بايثون
$PY - <<'E' 2>/dev/null || $PY -m pip install $PIPF numpy pillow "opencv-python-headless<5" >/dev/null 2>&1
import numpy, PIL, cv2
assert hasattr(cv2,'CascadeClassifier')
E
$PY -c "import numpy,PIL,cv2" 2>/dev/null && ok "بايثون (numpy · pillow · opencv)" || bad "مكتبات بايثون ناقصة"

# puppeteer-core
if [ ! -d "$H/node_modules/puppeteer-core" ]; then (cd "$H" && npm init -y >/dev/null 2>&1; npm i -s puppeteer-core >/dev/null 2>&1); fi
[ -d "$H/node_modules/puppeteer-core" ] && ok puppeteer-core || bad "puppeteer-core ناقص"
# V3: طبقة الموشن HTML — GSAP (رخصة GSAP المجانية، تشمل الاستخدام التجاري) + lottie-web (MIT). ما تنحط داخل البلاقن، تنزل من npm
if [ ! -d "$H/node_modules/gsap" ] || [ ! -d "$H/node_modules/lottie-web" ]; then (cd "$H" && npm i -s gsap lottie-web >/dev/null 2>&1); fi
# مكتبات القطع الجاهزة (ثلاثي الأبعاد والخرائط) — تنخدم محلياً بدل الإنترنت (engine/html/cdn-local.js)
if [ ! -d "$H/node_modules/three-0.147.0" ] || [ ! -d "$H/node_modules/us-atlas" ]; then (cd "$H" && npm i -s three d3 topojson-client us-atlas world-atlas three-0.147.0@npm:three@0.147.0 >/dev/null 2>&1); fi
# V4: قص الشخص من الخلفية (RobustVideoMatting ONNX — GPL-3.0، ينزل منفصل ما ينحط بالبلاقن) + onnxruntime
mkdir -p "$H/models"
[ -s "$H/models/rvm_mobilenetv3_fp32.onnx" ] || curl -sSLf --retry 3 -o "$H/models/rvm_mobilenetv3_fp32.onnx.part" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx && [ -s "$H/models/rvm_mobilenetv3_fp32.onnx.part" ] && mv "$H/models/rvm_mobilenetv3_fp32.onnx.part" "$H/models/rvm_mobilenetv3_fp32.onnx"
$PY -c "import onnxruntime" 2>/dev/null || $PY -m pip install $PIPF onnxruntime >/dev/null 2>&1
# V1.8: كاشف الكلام للقص النظيف (Silero VAD — MIT، نموذج ONNX داخل الحزمة، بدون torch)
$PY -c "import silero_vad" 2>/dev/null || $PY -m pip install $PIPF --no-deps silero-vad >/dev/null 2>&1
$PY -c "import silero_vad" 2>/dev/null && ok "كاشف الكلام (16_vadcut)" || bad "كاشف الكلام ناقص — 16_vadcut ما بيشتغل"
[ -s "$H/models/rvm_mobilenetv3_fp32.onnx" ] && $PY -c "import onnxruntime" 2>/dev/null && ok "قص الشخص (headout · cutout · behind)" || bad "قص الشخص ناقص — التخطيطات headout/cutout/behind ما بتشتغل"
[ -d "$H/node_modules/gsap" ] && ok "GSAP + lottie (طبقة HTML)" || bad "GSAP ناقص — مشاهد HTML ما بتشتغل (npm i gsap بـ$H)"

# كروم: موجود بالنظام · أو playwright (سحابة) · أو حزمة npm
CH="${CHROME_PATH:-}"
for c in "$CH" /opt/pw-browsers/chromium-*/chrome-linux/chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" /usr/bin/google-chrome /usr/bin/chromium /usr/bin/chromium-browser; do
  [ -n "$c" ] && [ -x "$c" ] && { CH="$c"; break; }; done
if [ -z "$CH" ] || [ ! -x "$CH" ]; then
  (cd "$H" && npm i -s @sparticuz/chromium >/dev/null 2>&1)
  CH=$(cd "$H" && node -e "require('@sparticuz/chromium').executablePath().then(p=>console.log(p))" 2>/dev/null)
fi
[ -x "$CH" ] && ok "كروم" || bad "ما لقيت كروم"

# التفريغ: whisper.cpp + large-v3 (GitHub — huggingface محجوب بالسحابة غالباً)
WB="$H/whisper.cpp/build/bin/whisper-cli"
BUNDLED="$HERE/../bin/linux-x64/whisper-cli"                       # نسخة جاهزة داخل البلقن (لينكس x86-64) — توفّر بناءها كل جلسة
if [ ! -x "$WB" ] && [ "$(uname -s)-$(uname -m)" = "Linux-x86_64" ] && [ -f "$BUNDLED" ]; then
  chmod +x "$BUNDLED" 2>/dev/null; "$BUNDLED" --help >/dev/null 2>&1 && WB="$BUNDLED"
fi
if [ ! -x "$WB" ]; then
  (cd "$H" && git clone -q --depth 1 https://github.com/ggml-org/whisper.cpp && cd whisper.cpp && \
   cmake -B build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_TESTS=OFF >/dev/null 2>&1 && \
   cmake --build build -j"$(nproc 2>/dev/null || sysctl -n hw.ncpu)" --target whisper-cli >/dev/null 2>&1)
fi
[ -x "$WB" ] && ok "whisper.cpp" || bad "whisper.cpp ما انبنى"
WM="$H/models/ggml-large-v3-q8_0.bin"; mkdir -p "$H/models"
if [ ! -s "$WM" ]; then
  curl -sSL --retry 3 -o "$WM" https://github.com/sergheinenov/whisper-large-v3-ggml/releases/download/v1.0.0/ggml-large-v3-q8_0.bin || true
  [ -s "$WM" ] || curl -sSL --retry 2 -o "$WM" https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-q8_0.bin || true
fi
[ -s "$WM" ] && [ "$(stat -c%s "$WM" 2>/dev/null || stat -f%z "$WM")" -gt 1000000000 ] && ok "موديل التفريغ" || bad "موديل التفريغ ما نزل"

# عزل الصوت: RNNoise (GitHub)
RN="$H/models/sh.rnnn"; [ -s "$RN" ] || curl -sSL --retry 3 -o "$RN" https://raw.githubusercontent.com/GregorR/rnnoise-models/master/somnolent-hogwash-2018-09-01/sh.rnnn || true
ffmpeg -hide_banner -filters 2>/dev/null | grep -q arnndn && [ -s "$RN" ] && ok "عزل الصوت (RNNoise)" || bad "عزل الصوت ناقص — التنظيف يكمّل بالفلاتر العادية"

cat > "$H/env" <<EOF
export CHROME_PATH="$CH"
export WHISPER_BIN="$(cd "$ENGINE" && pwd)/whisper_cached.py"
export WHISPER_REAL="$WB"
export WHISPER_MODEL="$WM"
export NODE_PATH="$H/node_modules"
EOF
echo "→ $H/env"

# V5.2 — محرّك Pro (facecammaxxing): بايثون (venv) + نماذج القص + Remotion. مرة وحدة ~3–5 دقايق.
PRO="$HERE/../../../pro/facecam"
if [ -d "$PRO" ]; then
  if [ -x "$PRO/.venv/bin/python" ] && [ -d "$PRO/remotion/node_modules/@remotion/renderer" ] && [ -d "$PRO/remotion/node_modules/@remotion/fonts" ]; then echo "✅ محرّك Pro"
  else
    [ -s "$PRO/models/rvm_mobilenetv3_fp32.onnx" ] || cp "$H/models/rvm_mobilenetv3_fp32.onnx" "$PRO/models/" 2>/dev/null || true
    (bash "$PRO/scripts/setup.sh" >/dev/null 2>&1 && (cd "$PRO/remotion" && npm install --no-audit --no-fund --loglevel=error @remotion/fonts@4.0.534 >/dev/null 2>&1) && echo "✅ محرّك Pro") || echo "⚠️ محرّك Pro ما اكتمل — bash $PRO/scripts/setup.sh"
  fi
fi

# كاشف الوجه YuNet: التحليل والقص يحتاجونه بـengine/models (ملفات onnx ما تنرفع مع الريبو) — ننسخه من محرّك Pro لو نزل هناك
YN="$ENGINE/models/yunet.onnx"; [ -s "$YN" ] || cp "$PRO/models/yunet.onnx" "$YN" 2>/dev/null
[ -s "$YN" ] && ok "كاشف الوجه" || bad "كاشف الوجه ناقص (engine/models/yunet.onnx) — inspect · analyze · matte ومحرّك Pro ما بيشتغلون"
for m_ in $(grep -oE "from '\./[A-Za-z]+'" "$PRO/remotion/src/effects/index.tsx" 2>/dev/null | sed "s|from './||;s|'||"); do
  [ -f "$PRO/remotion/src/effects/$m_.tsx" ] || [ -f "$PRO/remotion/src/effects/$m_.ts" ] || bad "ملف مؤثرات ناقص من الريبو: $m_.tsx — مؤثرات Pro ما بترندر"; done

[ -f "$PRO/remotion/src/effects/StudioLight.tsx" ] || bad "StudioLight.tsx ناقص — مؤثراته بس ما تشتغل، والباقي شغّال"

# V5.6 — باقي المحركات المفعّلة: الـ36 مؤثر · قوالب Novitckii · ghost-editor · المحاذاة الدقيقة
ROOTP="$HERE/../../../pro"
FX="$ROOTP/fx36"
if [ -d "$FX" ]; then
  if [ -d "$FX/node_modules/@remotion/renderer" ]; then echo "✅ الـ36 مؤثر"
  else (cd "$FX" && npm install --no-audit --no-fund --loglevel=error >/dev/null 2>&1 && npm install --no-audit --no-fund --loglevel=error @remotion/fonts@4.0.517 >/dev/null 2>&1 && echo "✅ الـ36 مؤثر") || echo "⚠️ الـ36 مؤثر: npm install فشل"; fi
fi
NV="$ROOTP/novitckii/kit"
if [ -d "$NV" ]; then
  [ -e "$NV/.venv" ] || ln -s ../../facecam/.venv "$NV/.venv" 2>/dev/null || true
  mkdir -p "$NV/models" "$NV/vendor"
  [ -s "$NV/models/rvm_mobilenetv3_fp32.onnx" ] || cp "$ROOTP/facecam/models/rvm_mobilenetv3_fp32.onnx" "$NV/models/" 2>/dev/null || true
  [ -s "$NV/vendor/gsap.min.js" ] || cp "$H/node_modules/gsap/dist/gsap.min.js" "$NV/vendor/" 2>/dev/null || curl -fsSL https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js -o "$NV/vendor/gsap.min.js" || true
  echo "✅ قوالب Novitckii (11)"
fi
GH="$ROOTP/ghost"
if [ -d "$GH" ]; then
  command -v whisper >/dev/null || $PY -m pip install $PIPF openai-whisper >/dev/null 2>&1 || true
  (bash "$GH/scripts/doctor.sh" >/dev/null 2>&1; echo "✅ ghost-editor (للتفاصيل: bash pro/ghost/scripts/doctor.sh)")
fi
# المحاذاة الدقيقة (MMS forced aligner، ONNX) — أول استخدام ينزّل النموذج من huggingface
$PY -c "import ctc_forced_aligner" 2>/dev/null || $PY -m pip install $PIPF ctc_forced_aligner >/dev/null 2>&1 || true
$PY -c "import ctc_forced_aligner" 2>/dev/null && echo "✅ المحاذاة الدقيقة" || echo "ℹ️ المحاذاة الدقيقة غير مثبتة — التوقيت يمشي على sync (طاقة الصوت)"
# المراجع من الروابط (يوتيوب/انستقرام/تيك توك) — اختياري
command -v yt-dlp >/dev/null || $PY -m pip install $PIPF yt-dlp >/dev/null 2>&1 || true

# خطوط المستخدم الخاصة (أي خط ما يجي مع الأداة): ملفاته بـ~/.konhub-editor-ai/fonts/ — المحركات تلقاه باسمه
mkdir -p "$HOME/.konhub-editor-ai/fonts"
