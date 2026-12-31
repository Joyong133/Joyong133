#!/bin/bash
# Builds build/haneulyeon.apk for Meta Quest.
# Needs on the PATH: godot (4.7.2 with its Android export templates), curl, unzip, a JDK 17 or newer.
# The Android SDK (platform 36, build tools 36) and the JDK are set in Godot's editor settings: Export > Android.
#   build.sh           release build
#   build.sh debug     debug build (slower, writes a full log)
set -e
cd "$(dirname "$0")/../.."
mode=${1:-release}; plug=game/addons/godotopenxrvendors
if [ ! -d "$plug" ]; then                                   # Godot OpenXR Vendors, MIT licence
	t=$(mktemp -d); curl -fL -o "$t/v.zip" "https://github.com/GodotVR/godot_openxr_vendors/releases/download/5.2.1-stable/godotopenxrvendorsaddon.zip"
	unzip -q "$t/v.zip" -d "$t/v"; mkdir -p game/addons; cp -r "$(find "$t/v" -type d -name godotopenxrvendors | head -1)" game/addons/; rm -r "$t"
fi
mkdir -p build
if command -v python3 > /dev/null; then python3 tools/lint.py; fi       # stops on one-line blocks that swallow the next elif or else
# a test key everybody knows, good for sideloading; a store release needs a key of its own
key="$PWD/tools/quest/debug.keystore"
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="${KEYSTORE:-$key}" GODOT_ANDROID_KEYSTORE_RELEASE_USER="${KEYSTORE_USER:-androiddebugkey}" GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="${KEYSTORE_PASSWORD:-android}"
export GODOT_ANDROID_KEYSTORE_DEBUG_PATH="$key" GODOT_ANDROID_KEYSTORE_DEBUG_USER=androiddebugkey GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD=android
[ -d game/android/build ] || extra=--install-android-build-template
[ -d game/.godot ] || godot --headless --xr-mode off --path game --import
godot --headless --xr-mode off --path game $extra "--export-$mode" Quest "$PWD/build/haneulyeon.apk"
ls -la build/haneulyeon.apk
