#!/bin/bash
# Manual APK packaging (Gradle daemon cannot use loopback sockets in this VM).
set -euo pipefail
cd "$(dirname "$0")"
source ./build-env.sh
export PATH="$JAVA_HOME/bin:$PATH"
PORT=0ad-0.28.0-android.5-source/port/android-port
BT=$ANDROID_SDK_ROOT/build-tools/36.0.0
AJAR=$ANDROID_SDK_ROOT/platforms/android-36/android.jar
WORK=$BUILD_ROOT/manual-apk
mkdir -p "$WORK/gen" "$WORK/classes" "$WORK/dex"
python3 "$PORT/scripts/patch-sdl-java.py"
python3 "$PORT/scripts/prepare-licenses.py"
"$BT/aapt2" compile --dir "$PORT/app/src/main/res" -o "$WORK/res.zip"
sed 's|<manifest |<manifest package="org.wildfiregames.zeroad" |' "$PORT/app/src/main/AndroidManifest.xml" > "$WORK/AndroidManifest.xml"
"$BT/aapt2" link -o "$WORK/unsigned.apk" \
  -I "$AJAR" \
  --manifest "$WORK/AndroidManifest.xml" \
  --java "$WORK/gen" \
  -A "$BUILD_ROOT/assets" \
  -0 zip \
  --min-sdk-version 29 --target-sdk-version 35 \
  --version-code 280005 --version-name 0.28.0-android.5 \
  "$WORK/res.zip"
find "$PORT/app/src/main/java" "$BUILD_ROOT/src/sdl/android-project/app/src/main/java" "$WORK/gen" -name '*.java' > "$WORK/sources.txt"
javac -encoding UTF-8 -nowarn -source 17 -target 17 -cp "$AJAR" -d "$WORK/classes" @"$WORK/sources.txt"
"$BT/d8" --lib "$AJAR" --min-api 29 --output "$WORK/dex" $(find "$WORK/classes" -name '*.class')
cd "$WORK"
cp unsigned.apk with-dex.apk
zip -q -0 with-dex.apk -j dex/classes.dex
mkdir -p lib/arm64-v8a
cp "$BUILD_ROOT"/jniLibs/arm64-v8a/*.so lib/arm64-v8a/
zip -q -0 with-dex.apk lib/arm64-v8a/*.so
"$BT/zipalign" -P 16 -f 4 with-dex.apk aligned.apk
KEYSTORE=$PWD/../keys/local-development.jks
mkdir -p "$(dirname "$KEYSTORE")"
if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -noprompt -keystore "$KEYSTORE" -storepass android -keypass android \
    -alias zeroad-local -keyalg RSA -keysize 2048 -validity 10000 \
    -dname 'CN=0 A.D. local Android build'
  chmod 600 "$KEYSTORE"
fi
OUT=$OLDPWD/0ad-0.28.0-android-arm64.apk
"$BT/apksigner" sign --ks "$KEYSTORE" --ks-key-alias zeroad-local \
  --ks-pass pass:android --key-pass pass:android --v1-signing-enabled false \
  --out "$OUT" aligned.apk
"$BT/apksigner" verify --verbose --print-certs "$OUT"
"$BT/zipalign" -c -P 16 4 "$OUT"
ls -lh "$OUT"
