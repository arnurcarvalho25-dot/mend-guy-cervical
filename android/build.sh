#!/bin/bash
# Gera o APK sem Android Studio. Ubuntu: apt install aapt apksigner zipalign dalvik-exchange libandroid-23-java default-jdk-headless
# Uso: FACE=face_landmarker.task POSE=pose_landmarker_lite.task KEY=chave.jks KEYPASS=senha android/build.sh saida.apk
set -euo pipefail
OUT=$(realpath -m "$1"); FACE=$(realpath "$FACE"); POSE=$(realpath "$POSE"); KEY=$(realpath "$KEY")
cd "$(dirname "$0")/.."; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
JAR=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}
A=$W/assets/www; mkdir -p "$A/mp/wasm" "$A/three/build" "$A/three/examples/jsm/loaders" "$A/three/examples/jsm/utils" "$W/res/mipmap-xxxhdpi" "$W/cls" "$W/npm"
(cd "$W/npm" && npm pack --silent @mediapipe/tasks-vision@0.10.14 three@0.160.0 >/dev/null && for f in *.tgz; do mkdir "${f%.tgz}" && tar xzf "$f" -C "${f%.tgz}"; done)
M=$W/npm/mediapipe-tasks-vision-0.10.14/package; T=$W/npm/three-0.160.0/package
cp "$M/vision_bundle.mjs" "$A/mp/"; cp "$M"/wasm/* "$A/mp/wasm/"
for f in build/three.module.js examples/jsm/loaders/GLTFLoader.js examples/jsm/utils/BufferGeometryUtils.js; do cp "$T/$f" "$A/three/$f"; done
cp "$FACE" "$A/face_landmarker.task"; cp "$POSE" "$A/pose_landmarker_lite.task"
cp head.glb icon-192.png manifest.webmanifest android/shim.js "$A/"; cp icon-192.png "$W/res/mipmap-xxxhdpi/icon.png"
sed -e 's#https://cdn.jsdelivr.net/npm/three@0.160.0/#./three/#g' \
 -e 's#https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/+esm#./mp/vision_bundle.mjs#' \
 -e 's#https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm#./mp/wasm#' \
 -e 's#https://storage.googleapis.com/[^'"'"']*/\([a-z_]*\.task\)#./\1#g' \
 -e 's#Depois da primeira abertura com internet[^<]*<br>##' -e 's# Modelos e biblioteca são baixados de serviços externos\.##' \
 -e "/^navigator.serviceWorker/d" -e 's#<script type="importmap">#<script src="shim.js"></script><script type="importmap">#' index.html > "$A/index.html"
if grep -nE "cdn\.jsdelivr|storage\.googleapis" "$A/index.html"; then echo "sobrou endereço externo"; exit 1; fi
javac -nowarn -source 8 -target 8 -encoding UTF-8 -bootclasspath "$JAR" -d "$W/cls" android/src/com/mendguy/cervical/*.java 2> >(grep -v warning >&2)
dalvik-exchange --dex --min-sdk-version=26 --output="$W/classes.dex" "$W/cls"
aapt package -f -M android/AndroidManifest.xml -S "$W/res" -A "$W/assets" -I "$JAR" -0 arsc -F "$W/u.apk"
(cd "$W" && aapt add u.apk classes.dex >/dev/null)
zipalign -f 4 "$W/u.apk" "$W/a.apk"
apksigner sign --ks "$KEY" --ks-pass "pass:$KEYPASS" --out "$OUT" "$W/a.apk"; rm -f "$OUT.idsig"
echo "OK $OUT"
