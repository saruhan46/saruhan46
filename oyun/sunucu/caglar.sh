#!/usr/bin/env bash
# Çağlar sunucusunun günlük işleri. kur.sh bunu /usr/local/bin/caglar olarak kurar.
set -euo pipefail
KOD=/opt/caglar; NODE=/opt/caglar-node/bin/node; AYAR=/etc/caglar.env; VERI=/var/lib/caglar; ALAN=$(cat /etc/caglar.alan); DAL=$(cat /etc/caglar.dal)
[ "$(id -u)" = 0 ] || { echo "Yönetici olarak çalıştırın: sudo caglar $*" >&2; exit 1; }
yaz() { local g; g=$(mktemp /etc/caglar.XXXXXX); { grep -v "^$1=" "$AYAR" || true; [ -z "$2" ] || echo "$1=$2"; } > "$g"; chmod 600 "$g"; mv "$g" "$AYAR"; }
ayakta() { for _ in $(seq 20); do curl -fs -m 3 http://127.0.0.1:3000/api/ayar >/dev/null && return 0; sleep 1; done; return 1; }
yenile() { systemctl restart caglar; ayakta || { journalctl -u caglar -n 15 --no-pager; echo "Oyun başlamadı." >&2; return 1; }; }
yedek() {
  [ -f "$VERI/oyun.db" ] || { echo "Henüz kayıt yok."; return 0; }
  mkdir -p "$VERI/yedek"; chmod 700 "$VERI/yedek"; local h; h=$VERI/yedek/oyun-$(date +%Y%m%d-%H%M%S).db
  "$NODE" --disable-warning=ExperimentalWarning -e 'const{DatabaseSync}=require("node:sqlite");const d=new DatabaseSync(process.argv[1]);d.exec("PRAGMA busy_timeout=10000");d.prepare("VACUUM INTO ?").run(process.argv[2])' "$VERI/oyun.db" "$h"
  chown -R caglar: "$VERI/yedek"; chown caglar: "$VERI"/oyun.db*
  find "$VERI/yedek" -name 'oyun-*.db' -printf '%T@ %p\n' | sort -rn | tail -n +15 | cut -d' ' -f2- | xargs -r -d '\n' rm --
  echo "Yedek alındı: $h (son 14 yedek saklanır)"
}
case ${1:-} in
  durum)
    systemctl is-active -q caglar && echo "Oyun: çalışıyor" || echo "Oyun: DURMUŞ (caglar kayit ile nedenine bakın)"
    curl -fs -m 8 "https://$ALAN/api/ayar" >/dev/null && echo "Adres: https://$ALAN açılıyor" || echo "Adres: https://$ALAN AÇILMIYOR"
    grep -q '^DENEME=1' "$AYAR" && echo "Geliştirici denemesi: AÇIK (herkes sınırsız)" || echo "Geliştirici denemesi: kapalı"
    grep -q '^GOOGLE_ID=' "$AYAR" && echo "Gmail girişi: açık" || echo "Gmail girişi: kurulmadı (caglar google)"
    echo "Son yedek: $(ls -t "$VERI/yedek" 2>/dev/null | head -1 || true)"; df -h --output=pcent / | tail -1 | sed 's/^ */Disk dolu: /' ;;
  guncelle)
    yedek; o=$(git -C "$KOD" rev-parse HEAD); git -C "$KOD" fetch -q --depth 1 origin "$DAL"; git -C "$KOD" checkout -qf --detach FETCH_HEAD
    if yenile; then install -m 755 "$KOD/oyun/sunucu/caglar.sh" /usr/local/bin/caglar.yeni; mv /usr/local/bin/caglar.yeni /usr/local/bin/caglar; echo "Güncellendi."
    else git -C "$KOD" checkout -qf --detach "$o"; yenile && echo "Yeni sürüm açılmadı; eskisine dönüldü." >&2; exit 1; fi ;;
  google)
    echo "Google Cloud Console'daki yönlendirme adresi (Authorized redirect URI):"; echo "  https://$ALAN/api/google/donus"; echo
    read -rp "İstemci kimliği (Client ID): " i; read -rsp "İstemci sırrı (Client secret, yazarken görünmez): " s; echo
    i=${i// /}; s=${s// /}; [[ "$i" =~ ^[A-Za-z0-9._-]+\.apps\.googleusercontent\.com$ ]] || { echo "Kimlik .apps.googleusercontent.com ile bitmeli." >&2; exit 1; }
    [[ "$s" =~ ^[A-Za-z0-9._-]{10,}$ ]] || { echo "Sır eksik ya da hatalı görünüyor." >&2; exit 1; }
    yaz GOOGLE_ID "$i"; yaz GOOGLE_SIR "$s"; yaz ADRES "https://$ALAN"; yenile; echo "Gmail girişi açıldı: https://$ALAN" ;;
  deneme)
    case ${2:-} in ac) yaz DENEME 1 ;; kapat) yaz DENEME 0 ;; *) echo "caglar deneme ac  ya da  caglar deneme kapat"; exit 1 ;; esac; yenile; [ "$2" = ac ] && echo "Geliştirici denemesi açıldı." || echo "Geliştirici denemesi kapandı." ;;
  yedek) yedek ;;
  kayit) journalctl -u caglar -u caddy -n 60 --no-pager ;;
  *) echo "Kullanım: caglar durum | guncelle | google | deneme ac/kapat | yedek | kayit" ;;
esac
