#!/usr/bin/env bash
# Çağlar oyun sunucusunu boş bir Ubuntu 24.04 makineye kurar: oyun, HTTPS, güvenlik duvarı, günlük yedek, "caglar" komutu.
# Yeniden çalıştırmak güvenlidir; oyuncu kayıtlarına ve ayarlara dokunmaz.
# Kullanım: bash <(curl -fsSL https://raw.githubusercontent.com/saruhan46/saruhan46/claude/admiring-franklin-m4jhl7/oyun/sunucu/kur.sh)
set -euo pipefail
DEPO=${DEPO:-https://github.com/saruhan46/saruhan46}; DAL=${DAL:-claude/admiring-franklin-m4jhl7}
KOD=/opt/caglar; NODE=/opt/caglar-node; AYAR=/etc/caglar.env
de() { printf '\n\033[1;33m>> %s\033[0m\n' "$*"; }
dur() { printf '\n\033[1;31mDURDU: %s\033[0m\n' "$*" >&2; exit 1; }
trap 'echo; echo "Kurulum $LINENO. satırda durdu. Yukarıdaki son satırları kopyalayıp gönderin." >&2' ERR
[ "$(id -u)" = 0 ] || dur "Yönetici (root) olarak çalıştırın: önce  sudo -i  yazın, sonra komutu yineleyin."
command -v apt-get >/dev/null || dur "Bu betik Ubuntu 24.04 içindir."
case $(uname -m) in x86_64) MIM=x64 ;; aarch64) MIM=arm64 ;; *) dur "Desteklenmeyen işlemci: $(uname -m)" ;; esac

IP=$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p' || true)
eski=$(cat /etc/caglar.alan 2>/dev/null || true)
echo "Çağlar sunucu kurulumu. Bu makinenin adresi: ${IP:-bilinmiyor}"
echo "Oyunun alan adını yazın (örnek: oyun.siteniz.com)."
[ -n "$eski" ] && echo "Boş bırakırsanız şimdiki ad kalır: $eski" || echo "Alan adınız yoksa boş bırakın; deneme için geçici bir ad kullanılır."
read -rp "Alan adı: " ALAN
ALAN=${ALAN#http*://}; ALAN=${ALAN%%/*}; ALAN=${ALAN,,}; ALAN=${ALAN// /}
if [ -z "$ALAN" ]; then ALAN=${eski:-${IP//./-}.sslip.io}; fi
[[ "$ALAN" =~ ^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$ ]] || dur "Alan adı geçersiz görünüyor: $ALAN"
if [ -n "$IP" ] && ! getent ahostsv4 "$ALAN" | grep -q "^$IP "; then
  echo "UYARI: $ALAN şu an $IP adresini göstermiyor. Alan adı panelinde A kaydını $IP yapın; yayılması zaman alabilir."
  read -rp "Yine de sürdürülsün mü? (e/h): " c; [[ "$c" =~ ^[eE] ]] || { echo "Kaydı düzeltip komutu yeniden çalıştırın."; exit 0; }
fi
if [ ! -f "$AYAR" ]; then
  echo "Geliştirici denemesi açılsın mı? Açıkken HERKES için bekleme ve kaynak sınırı kalkar."
  read -rp "Denemek için e, gerçek oyun için h (e/h): " c; [[ "$c" =~ ^[eE] ]] && DENEME=1 || DENEME=0
fi

de "1/6 Sistem paketleri"
export DEBIAN_FRONTEND=noninteractive
apt-get -o DPkg::Lock::Timeout=300 update -q
apt-get -o DPkg::Lock::Timeout=300 install -yq git curl ca-certificates caddy ufw unattended-upgrades

de "2/6 Node.js"
G=$(mktemp -d); U=https://nodejs.org/dist/latest-v22.x
curl -fsSL "$U/SHASUMS256.txt" -o "$G/ozet"; D=$(grep -o "node-v[0-9.]*-linux-$MIM.tar.gz" "$G/ozet" | head -1)
if [ "$(cat "$NODE/surum" 2>/dev/null || true)" != "$D" ]; then
  curl -fL --progress-bar "$U/$D" -o "$G/$D"; (cd "$G" && grep " $D\$" ozet | sha256sum -c -)
  rm -rf "$NODE.yeni"; mkdir "$NODE.yeni"; tar -xzf "$G/$D" -C "$NODE.yeni" --strip-components=1; echo "$D" > "$NODE.yeni/surum"
  rm -rf "$NODE.eski"; [ ! -d "$NODE" ] || mv "$NODE" "$NODE.eski"; mv "$NODE.yeni" "$NODE"; rm -rf "$NODE.eski"
fi
rm -rf "$G"

de "3/6 Oyun dosyaları"
if [ -d "$KOD/.git" ]; then git -C "$KOD" fetch -q --depth 1 origin "$DAL"; git -C "$KOD" checkout -qf --detach FETCH_HEAD
else
  git clone -q --depth 1 --filter=blob:none --no-checkout --branch "$DAL" "$DEPO" "$KOD"
  git -C "$KOD" sparse-checkout set --no-cone /oyun/server /oyun/shared /oyun/public /oyun/sunucu /oyun/package.json; git -C "$KOD" checkout -qf --detach
fi

de "4/6 Oyun hizmeti"
id caglar >/dev/null 2>&1 || useradd --system --home-dir /var/lib/caglar --shell /usr/sbin/nologin caglar
echo "$ALAN" > /etc/caglar.alan; echo "$DAL" > /etc/caglar.dal
if [ ! -f "$AYAR" ]; then (umask 077; printf 'PORT=3000\nDINLE=127.0.0.1\nHTTPS=1\nPROXY=1\nVERITABANI=/var/lib/caglar/oyun.db\nDENEME=%s\n' "$DENEME" > "$AYAR"); fi
# Alan adı değiştiyse Google dönüş adresi de değişir
sed -i "s#^ADRES=.*#ADRES=https://$ALAN#" "$AYAR"
cat > /etc/systemd/system/caglar.service <<S
[Unit]
Description=Çağlar oyun sunucusu
After=network.target
[Service]
User=caglar
WorkingDirectory=$KOD/oyun
EnvironmentFile=$AYAR
ExecStart=$NODE/bin/node --disable-warning=ExperimentalWarning server/index.js
Restart=always
RestartSec=3
StateDirectory=caglar
StateDirectoryMode=0700
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
[Install]
WantedBy=multi-user.target
S
cat > /etc/systemd/system/caglar-yedek.service <<S
[Unit]
Description=Çağlar günlük yedek
[Service]
Type=oneshot
ExecStart=/usr/local/bin/caglar yedek
S
cat > /etc/systemd/system/caglar-yedek.timer <<S
[Unit]
Description=Çağlar günlük yedek
[Timer]
OnCalendar=*-*-* 04:10
Persistent=true
[Install]
WantedBy=timers.target
S
install -m 755 "$KOD/oyun/sunucu/caglar.sh" /usr/local/bin/caglar
systemctl daemon-reload; systemctl enable -q caglar caglar-yedek.timer; systemctl restart caglar; systemctl start caglar-yedek.timer

de "5/6 HTTPS ve güvenlik duvarı"
C=/etc/caddy/Caddyfile
if [ -f $C ] && ! grep -q "^# caglar" $C; then cp $C "$C.onceki"; fi
printf '# caglar: kur.sh yazar\n%s {\n\tencode gzip\n\treverse_proxy 127.0.0.1:3000\n}\n' "$ALAN" > $C
caddy validate --config $C --adapter caddyfile >/dev/null 2>&1 || dur "HTTPS ayarı geçersiz."
systemctl enable -q caddy; systemctl restart caddy
for p in $(sshd -T 2>/dev/null | awk '$1=="port"{print $2}' | sort -u) 22 80 443; do ufw allow "$p/tcp" >/dev/null; done; ufw --force enable >/dev/null

de "6/6 Kontrol"
ok=; for _ in $(seq 20); do curl -fs -m 3 http://127.0.0.1:3000/api/ayar >/dev/null && { ok=1; break; }; sleep 1; done
[ -n "$ok" ] || { journalctl -u caglar -n 20 --no-pager || true; dur "Oyun başlamadı. Yukarıdaki satırları gönderin."; }
echo "Oyun çalışıyor. HTTPS belgesi alınıyor (bir iki dakika sürebilir)..."
ok=; for _ in $(seq "${BEKLE:-30}"); do curl -fs -m 5 "https://$ALAN/api/ayar" >/dev/null && { ok=1; break; }; sleep 4; done
if [ -n "$ok" ]; then printf '\n\033[1;32mHAZIR: https://%s\033[0m\n' "$ALAN"
else printf '\nOyun kuruldu ama https://%s henüz açılmıyor. Alan adı %s adresini göstermeli ve sağlayıcının güvenlik duvarında 80 ve 443 açık olmalı.\nBirkaç dakika sonra  caglar durum  yazarak bakın.\n' "$ALAN" "$IP"; fi
echo "Komutlar: caglar durum | caglar guncelle | caglar google | caglar deneme ac/kapat | caglar yedek | caglar kayit"
