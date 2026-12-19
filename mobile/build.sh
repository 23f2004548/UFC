#!/usr/bin/env bash
# Run from repository root. Supply Android SDK paths and a private signing key.
set -euo pipefail
: "${SDK_JAR:?}" "${BUILD_TOOLS:?}" "${KEYSTORE:?}" "${STORE_PASS:?}"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
mkdir -p "$out"/{classes,res/drawable-nodpi,dex}
(cd frontend && VITE_PUBLIC_ARCHIVE=1 VITE_ANDROID=1 npm run build)
"${PYTHON:-python}" backend/export_public.py
cp frontend/public/icon-512.png "$out/res/drawable-nodpi/icon.png"
"$BUILD_TOOLS/aapt2" compile --dir "$out/res" -o "$out/resources.zip"
"$BUILD_TOOLS/aapt2" link -I "$SDK_JAR" --manifest mobile/AndroidManifest.xml -A frontend/dist -o "$out/base.apk" "$out/resources.zip"
if [[ -n "${ECJ:-}" ]];then
 java -jar "$ECJ" -1.8 -proc:none -classpath "$SDK_JAR" -d "$out/classes" mobile/MainActivity.java
else
 javac --release 8 -classpath "$SDK_JAR" -d "$out/classes" mobile/MainActivity.java
fi
"$BUILD_TOOLS/d8" --lib "$SDK_JAR" --min-api 26 --output "$out/dex" "$out"/classes/app/roundbook/archive/*.class
(cd "$out/dex" && zip -q -0 "$out/base.apk" classes.dex)
"$BUILD_TOOLS/zipalign" -f 4 "$out/base.apk" "$out/aligned.apk"
"$BUILD_TOOLS/apksigner" sign --ks "$KEYSTORE" --ks-pass env:STORE_PASS --out Roundbook.apk "$out/aligned.apk"
"$BUILD_TOOLS/apksigner" verify --verbose Roundbook.apk
