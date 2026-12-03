#!/usr/bin/env bash
set -euo pipefail
APK="kila_latest/reconstructed_project/app/build/outputs/apk/debug/app-debug.apk"
test -s "$APK"
adb wait-for-device
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
adb logcat -c
adb install -r "$APK"
adb shell monkey -p com.kila.audioeq -c android.intent.category.LAUNCHER 1
sleep 8
adb shell pidof com.kila.audioeq >/dev/null

python3 .github/scripts/emulator_ui_smoke.py

if adb logcat -d -s AndroidRuntime:E | grep -q "FATAL EXCEPTION"; then
  adb logcat -d -s AndroidRuntime:E
  echo "Android runtime crash detected" >&2
  exit 1
fi
echo "ANDROID_EMULATOR_SMOKE=PASS"
