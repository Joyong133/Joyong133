#!/bin/bash
# usage: build.sh linux|android   (GCPP = godot-cpp checkout already built with scons, NDK = Android NDK)
set -e; cd "$(dirname "$0")"; OUT=../app/bin; mkdir -p $OUT; I="-I$GCPP/include -I$GCPP/gen/include -I$GCPP/gdextension"
if [ "$1" = android ]; then CXX=$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android29-clang++; L=$GCPP/bin/libgodot-cpp.android.template_release.arm64.a; O=$OUT/libkworld.android.arm64.so; F="-DANDROID_ENABLED -DUNIX_ENABLED -Wl,-z,max-page-size=16384 -static-libstdc++ -llog"
else CXX=g++; L=$GCPP/bin/libgodot-cpp.linux.template_debug.x86_64.a; O=$OUT/libkworld.linux.x86_64.so; F="-DLINUX_ENABLED -DUNIX_ENABLED -DDEBUG_ENABLED"; fi
$CXX -std=c++20 -O2 -fPIC -shared -fno-exceptions -fvisibility=hidden -DTHREADS_ENABLED -DGDEXTENSION -w $I src/kworld.cpp src/register.cpp $L $F -lm -o $O; ls -la $O
