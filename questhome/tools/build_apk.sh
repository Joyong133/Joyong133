#!/bin/bash
# Builds and signs the APK with the plain Android SDK tools (no Gradle, no network).
# usage: ANDROID_HOME=... OPENXR_AAR_DIR=<unpacked openxr_loader_for_android> KEYSTORE=... KEYSTORE_PASS=... tools/build_apk.sh OUT.apk
set -euo pipefail
cd "$(dirname "$0")/.."
SDK=${ANDROID_HOME:-/root/android-sdk}; BT=$SDK/build-tools/34.0.0; NDK=$SDK/ndk/28.2.13676358; JAR=$SDK/platforms/android-34/android.jar
OUT=$(realpath -m "$1"); B=${BUILD_DIR:-build/apk}; mkdir -p "$B/lib/arm64-v8a" "$(dirname "$OUT")"
CXX=$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang++
CC=$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang
XR=$OPENXR_AAR_DIR/prefab/modules; GLUE=$NDK/sources/android/native_app_glue
F="-O2 -fPIC -ffunction-sections -fdata-sections -fno-exceptions -fno-rtti -std=c++17 -Wall -Wno-unused -I$XR/headers/include -I$GLUE"
pids=()
for f in xr_main gfx world ui audio; do $CXX $F -c app/src/main/cpp/$f.cpp -o "$B/$f.o" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
$CC -O2 -fPIC -c $GLUE/android_native_app_glue.c -o "$B/glue.o"
$CXX -shared -static-libstdc++ -Wl,--gc-sections -Wl,-z,max-page-size=16384 -Wl,--no-undefined -Wl,-soname,libhomevr.so -u ANativeActivity_onCreate -s \
  "$B"/{xr_main,gfx,world,ui,audio,glue}.o "$XR/openxr_loader/libs/android.arm64-v8a/libopenxr_loader.so" -landroid -lEGL -lGLESv3 -llog -laaudio -lm -o "$B/lib/arm64-v8a/libhomevr.so"
cp "$XR/openxr_loader/libs/android.arm64-v8a/libopenxr_loader.so" "$B/lib/arm64-v8a/"
$BT/aapt2 compile --dir app/src/main/res -o "$B/res.zip"
sed 's/<manifest /<manifest package="com.myhomevr.app" /' app/src/main/AndroidManifest.xml > "$B/AndroidManifest.xml"
$BT/aapt2 link -o "$B/base.apk" -I "$JAR" --manifest "$B/AndroidManifest.xml" -A app/src/main/assets -0 hsc -0 bin \
  --min-sdk-version 29 --target-sdk-version 34 --version-code "${VERSION_CODE:-1}" --version-name "${VERSION_NAME:-1.0}" "$B/res.zip"
(cd "$B" && zip -q -0 base.apk lib/arm64-v8a/*.so)
$BT/zipalign -f -P 16 4 "$B/base.apk" "$B/aligned.apk" 2>/dev/null || $BT/zipalign -f -p 4 "$B/base.apk" "$B/aligned.apk"
$BT/apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KEYSTORE_PASS" --out "$OUT" "$B/aligned.apk"
$BT/apksigner verify --verbose "$OUT" | head -5
