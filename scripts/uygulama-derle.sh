#!/usr/bin/env bash
# S30.5: telefon uygulamasını bu bilgisayarda derler (Expo'nun bulutu ve hesabı kullanılmaz).
#
#   scripts/uygulama-derle.sh             # telefon için APK (arm) → uygulama/dist/ayinedar-<sürüm>.apk
#   scripts/uygulama-derle.sh emulator    # öykünücü için (x86_64) → uygulama/dist/ayinedar-emulator.apk
#
#   scripts/uygulama-derle.sh magaza      # Google Play'e yüklenecek, kendi anahtarımızla imzalı → uygulama/dist/ayinedar-<sürüm>.aab
#
#   SUNUCU=http://localhost:8010/api/v1/ scripts/uygulama-derle.sh emulator   # yereldeki servisle (adb reverse)
#
# Gerekenler: JDK 17 (~/Android/jdk-17), Android SDK (~/Android/Sdk; platform 37, build-tools 37.0.0, NDK 27.1). `android/`
# klasörü `app.json`'dan her seferinde üretilir, elle düzenlenmez, depoya girmez. Prototip şablonun herkesçe bilinen
# deneme anahtarıyla imzalanır. Mağazaya giden sürümün yükleme anahtarı `~/Android/ayinedar-imza/`'dadır (S30.7; depoya
# girmez, yedeği kullanıcıdadır), o sürüm prototipin üstüne kurulmaz. Her yüklemede `versionCode` artırılır.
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
gorev=assembleRelease cikti=apk/release/app-release.apk uzanti=apk
if [[ "${1:-}" == magaza ]]; then
    anahtar="${IMZA:-$HOME/Android/ayinedar-imza}"
    [[ -f $anahtar/yukleme.jks ]] || { echo "yükleme anahtarı yok: $anahtar"; exit 1; }
    gorev=bundleRelease cikti=bundle/release/app-release.aab uzanti=aab
fi
# Gradle süreçleri işten sonra saatlerce açık kalıp ≈11 GB tutuyordu, bilgisayarın belleği doldu (2026-12-23): derleyici
# aynı süreçte çalışır, iş bitince (yarıda kalsa da) süreç kapatılır. Öykünücü açıkken derlenmez.
trap '(cd android && ./gradlew --stop >/dev/null 2>&1) || true' EXIT
(cd android && nice ./gradlew --console=plain -q "$gorev" -PreactNativeArchitectures="$abi" --max-workers=4 \
    -Pkotlin.compiler.execution.strategy=in-process -Dorg.gradle.jvmargs="-Xmx4g -XX:MaxMetaspaceSize=1g")
mkdir -p dist && cp "android/app/build/outputs/$cikti" "dist/$ad.$uzanti"
if [[ $uzanti == aab ]]; then
    # şablonun deneme imzası çıkarılır, kendi anahtarımızla imzalanır (parola komut satırına yazılmaz)
    zip -qd "dist/$ad.aab" 'META-INF/*.SF' 'META-INF/*.RSA' 'META-INF/MANIFEST.MF'
    "$JAVA_HOME/bin/jarsigner" -keystore "$anahtar/yukleme.jks" -storepass:file "$anahtar/parola.txt" \
        -sigalg SHA256withRSA -digestalg SHA-256 "dist/$ad.aab" yukleme >/dev/null
    "$JAVA_HOME/bin/keytool" -J-Duser.language=en -printcert -jarfile "dist/$ad.aab" | grep "Owner: CN=Ayinedar" >/dev/null \
        || { echo "paket yükleme anahtarıyla imzalanmadı"; exit 1; }
fi
ls -la "dist/$ad.$uzanti"
