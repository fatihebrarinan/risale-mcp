#!/usr/bin/env bash
# S30.5: telefon uygulamasını bu bilgisayarda derler (Expo'nun bulutu ve hesabı kullanılmaz).
#
#   scripts/uygulama-derle.sh             # telefon için APK (arm) → uygulama/dist/ayinedar-<sürüm>.apk
#   scripts/uygulama-derle.sh emulator    # öykünücü için (x86_64) → uygulama/dist/ayinedar-emulator.apk
#
#   SUNUCU=http://localhost:8010/api/v1/ scripts/uygulama-derle.sh emulator   # yereldeki servisle (adb reverse)
#
# Gerekenler: JDK 17 (~/Android/jdk-17), Android SDK (~/Android/Sdk; platform 37, build-tools 37.0.0, NDK 27.1). `android/`
# klasörü `app.json`'dan her seferinde üretilir, elle düzenlenmez, depoya girmez. Prototip şablonun herkesçe bilinen
# deneme anahtarıyla imzalanır: mağazaya gidecek sürümün anahtarı ayrıdır (S30.7) ve o sürüm prototipin üstüne kurulmaz.
set -euo pipefail
cd "$(dirname "$0")/../uygulama"
export JAVA_HOME="${JAVA_HOME:-$HOME/Android/jdk-17}" ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
export EXPO_NO_TELEMETRY=1 CI=1 NODE_ENV=production
[[ -d node_modules ]] || npm ci --no-audit --no-fund
npx tsc --noEmit
npx expo prebuild --platform android --no-install >/dev/null
surum=$(node -p "require('./app.json').expo.version")
if [[ "${1:-}" == emulator ]]; then abi=x86_64 ad=ayinedar-emulator; else abi=arm64-v8a,armeabi-v7a ad=ayinedar-$surum; fi
# yereldeki servis https değil: şifresiz bağlantı yalnız bu deneme derlemesinde açılır
export EXPO_PUBLIC_SUNUCU=""
if [[ "${1:-}" == emulator && -n "${SUNUCU:-}" ]]; then
    export EXPO_PUBLIC_SUNUCU="$SUNUCU"; ad=ayinedar-yerel
    sed -i 's/<application /<application android:usesCleartextTraffic="true" /' android/app/src/main/AndroidManifest.xml
fi
(cd android && nice ./gradlew --console=plain -q assembleRelease -PreactNativeArchitectures="$abi" -Dorg.gradle.jvmargs="-Xmx4g -XX:MaxMetaspaceSize=1g")
mkdir -p dist && cp android/app/build/outputs/apk/release/app-release.apk "dist/$ad.apk"
ls -la "dist/$ad.apk"
