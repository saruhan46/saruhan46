#!/usr/bin/env bash
# Oyunun APK'sını üretir: kendiliğinden internetsiz deneme sürümü; SUNUCU=https://adres verilirse o sunucuya bağlanan çevrimiçi sürüm. Gerekenler: JDK 17+, Android SDK (platforms;android-34, build-tools;35.0.0).
# Kullanım: ANDROID_HOME=... ANAHTAR=/güvenli/yer/caglar.jks bash android/yap.sh [sürüm no]
# Anahtar yoksa üretilir. Depoya koymayın; aynı anahtar olmadan yeni sürüm eskisinin üstüne kurulmaz.
set -euo pipefail
cd "$(dirname "$0")"; : "${ANDROID_HOME:?SDK yolu gerekli}"; : "${ANAHTAR:?imza dosyası yolu gerekli}"
BT=$ANDROID_HOME/build-tools/35.0.0; JAR=$ANDROID_HOME/platforms/android-34/android.jar; NO=${1:-1}; C=$(mktemp -d); trap 'rm -rf "${C:?}"' EXIT
mkdir -p "$C/assets/www/js" "$C/siniflar" "$C/dex" "$C/res/mipmap-xxxhdpi" cikti
mkdir -p "$C/res/values"; cp -r res/. "$C/res/"; cp ../public/img/ikon192.png "$C/res/mipmap-xxxhdpi/ikon.png"
SUNUCU=${SUNUCU:-}; M=$C/AndroidManifest.xml; cp AndroidManifest.xml "$M"
if [ -n "$SUNUCU" ]; then
  [[ "$SUNUCU" =~ ^https://[A-Za-z0-9.-]+(:[0-9]+)?/?$ ]] || { echo "SUNUCU https://adres biçiminde olmalı" >&2; exit 1; }
  echo "<resources><string name=\"sunucu\" translatable=\"false\">${SUNUCU%/}/</string></resources>" > "$C/res/values/sunucu.xml"
  sed -i 's#^  <application#  <uses-permission android:name="android.permission.INTERNET"/>\n&#; s#^    </activity>#      <intent-filter><action android:name="android.intent.action.VIEW"/><category android:name="android.intent.category.DEFAULT"/><category android:name="android.intent.category.BROWSABLE"/><data android:scheme="caglar" android:host="giris"/></intent-filter>\n&#' "$M"
else
  cp -r ../public/. "$C/assets/www/"; cp -r ../shared "$C/assets/www/shared"; cp yerel.js "$C/assets/www/js/"
  [ "${DENEME:-1}" = 1 ] || sed -i 's/^const DENEME = true;/const DENEME = false;/' "$C/assets/www/js/yerel.js"
  sed -i 's#<script type="module" src="/js/main.js">#<script type="module" src="/js/yerel.js"></script>\n&#' "$C/assets/www/index.html"; grep -q yerel.js "$C/assets/www/index.html"
fi
"$BT/aapt2" compile --dir "$C/res" -o "$C/res.zip"
"$BT/aapt2" link -o "$C/a.apk" -I "$JAR" --manifest "$M" -A "$C/assets" -0 webp -0 png -0 woff2 -0 mp3 --min-sdk-version 26 --target-sdk-version 34 --version-code "$NO" --version-name "1.$NO" "$C/res.zip"
javac -nowarn --release 11 -cp "$JAR" -d "$C/siniflar" src/oyun/caglar/Ana.java
"$BT/d8" --release --min-api 26 --lib "$JAR" --output "$C/dex" $(find "$C/siniflar" -name '*.class')
(cd "$C/dex" && zip -q "$C/a.apk" classes.dex)
"$BT/zipalign" -f 4 "$C/a.apk" "$C/b.apk"
[ -f "$ANAHTAR" ] || keytool -genkeypair -keystore "$ANAHTAR" -storepass caglar-deneme -alias caglar -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Caglar"
"$BT/apksigner" sign --ks "$ANAHTAR" --ks-pass pass:caglar-deneme --out cikti/caglar.apk "$C/b.apk"
"$BT/apksigner" verify --verbose cikti/caglar.apk | grep -E "^Verifies|v2|v3"; ls -lh cikti/caglar.apk
