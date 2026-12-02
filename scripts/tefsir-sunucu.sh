#!/usr/bin/env bash
# Tefsir sunucusunun ayrı makinesi (kullanıcının kararı, 2026-11-07: risale ve hadis bir makinede, tefsir ileride
# büyüyeceği için ayrı makinede). Makine yalnız Tailscale'den erişilir; dışarıya ana makinenin Caddy'si açar
# (tefsir.risalemcp.com ve eski yol mcp.risalemcp.com/tefsir → <tailscale adresi>:8002/mcp). Sertifika, alan adı ve
# site ana makinede kalır.
#
# Önce (kullanıcı, Hetzner panelinde): Ubuntu 24.04, en az 4 GB bellek (CAX11 ya da CX22; tefsir süreci ≈1,5 GB),
# SSH anahtarı ~/.ssh/risale_hetzner.pub; makinede `tailscale up` (giriş bağlantısı kullanıcının hesabıyla).
#
#   TEFSIR_HOST=root@<tailscale adresi> scripts/tefsir-sunucu.sh kur      # ilk kurulum: kullanıcı, uv, güvenlik duvarı
#   TEFSIR_HOST=root@<tailscale adresi> scripts/tefsir-sunucu.sh gonder   # kod, tefsir profilinin verisi, servis
#   scripts/tefsir-sunucu.sh auth debug-url --new | --revoke   # gizli hata ayıklama adresi (tefsir.risalemcp.com/mcp/<anahtar>)
#   scripts/tefsir-sunucu.sh auth usage --user '(debug)' --params   # o adresten gelen isteklerin kaydı
#   scripts/tefsir-sunucu.sh status | restart | logs
#   PROFIL=klasik scripts/tefsir-sunucu.sh gonder | auth … | status   # klasik eserler sunucusu (E2.4, 8003, /klasik)
#   scripts/tefsir-sunucu.sh gonder --kod   # yalnız kod ve servis (veritabanı ve vektörler gitmez; araç çıktısı kaydı
#                                           # yine alınır): evden 1,3 GB göndermemek için (S13.17, 2026-11-26)
#   scripts/tefsir-sunucu.sh auth internal-key --new sohbet   # sohbetin iç erişim adresi (S13.17; sınırsız, girdisiz)
#
# Sonra ana makinede docs/Caddyfile'a /tefsir bloğu (adresle) eklenir ve scripts/deploy.sh --code çalışır.
# Kullanım kaydı (auth.db) bu makinede ayrı tutulur.
set -euo pipefail

HOST="${TEFSIR_HOST:-root@100.98.98.62}"   # tefsir-mcp (Hetzner CAX21, 8 GB; Tailscale)
# Aynı makinede klasik eserler sunucusu da durur (E2.4, 8003): PROFIL=klasik ile bütün komutlar onun içindir.
P="${PROFIL:-tefsir}"
case "$P" in tefsir|klasik) ;; *) echo "PROFIL tefsir ya da klasik olmalı"; exit 2 ;; esac
SERVICE="risale-mcp-$P"
KEY="${RISALE_KEY:-$HOME/.ssh/risale_hetzner}"
DEST=/home/risale/risale-mcp
SSH=(ssh -i "$KEY" -o BatchMode=yes)
cd "$(dirname "$0")/.."

case "${1:-}" in
kur)
    "${SSH[@]}" "$HOST" "set -e; export DEBIAN_FRONTEND=noninteractive
        apt-get update -q >/dev/null && apt-get install -y -q rsync ufw >/dev/null
        id risale >/dev/null 2>&1 || useradd -m -s /bin/bash risale
        su - risale -c 'command -v ~/.local/bin/uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null'
        ufw default deny incoming >/dev/null; ufw default allow outgoing >/dev/null
        ufw allow in on tailscale0 >/dev/null; ufw --force enable >/dev/null
        mkdir -p $DEST/data/dist/tefsir/vectors $DEST/data/dist/klasik/vectors $DEST/data/library/kuran && chown -R risale:risale /home/risale
        echo kuruldu; ufw status | head -5"
    ;;
gonder)
    if [[ -z "${YAYIN_AGACI:-}${YAYIN_ELLE:-}" ]]; then   # B17: gönderim yalnız ortak akıştan (kilit, master'ın commit'i)
        echo "doğrudan çalıştırılmaz: scripts/yayin.sh <tefsir|tefsir-kod|klasik|klasik-kod> --not \"<iş>\" (acil durumda, kullanıcı isterse: YAYIN_ELLE=1)" >&2
        exit 2
    fi
    # H0/H1: profilin sürüm etiketi ve kendi çağrı setiyle son `<profil>-yayin-*` kaydına karşı araç çıktısı
    SNAPSHOTS=data/interim/tool_snapshot
    STAMP=$(date +%Y%m%d-%H%M%S)
    [[ "${2:-}" == "--kod" ]] || uv run python -m risale_mcp.manifest release --profile "$P"
    PREV=$(ls -d "$SNAPSHOTS"/"$P"-yayin-* 2>/dev/null | sort | tail -1 | xargs -r basename || true)
    uv run python -m risale_mcp.tool_snapshot record "$P-aday-$STAMP" --profile "$P"
    if [[ -n "$PREV" ]]; then
        # shellcheck disable=SC2086
        uv run python -m risale_mcp.tool_snapshot compare "$PREV" "$P-aday-$STAMP" --expect ${TEFSIR_EXPECT:-} \
            || { echo "$P araç çıktısında beklenmeyen fark: gönderilmedi"; exit 1; }
    fi
    git ls-files -z | rsync -az --from0 --files-from=- -e "${SSH[*]}" ./ "$HOST:$DEST/"
    if [[ "${2:-}" != "--kod" ]]; then
        "${SSH[@]}" "$HOST" "mkdir -p $DEST/data/dist/$P/vectors"
        rsync -az --info=progress2 -e "${SSH[*]}" "data/dist/$P/risale.db" "$HOST:$DEST/data/dist/$P/risale.db"
        rsync -az --delete -e "${SSH[*]}" "data/dist/$P/vectors/" "$HOST:$DEST/data/dist/$P/vectors/"
        rsync -az -e "${SSH[*]}" data/library/kuran/quran.json "$HOST:$DEST/data/library/kuran/"
    else
        echo "yalnız kod: veritabanı ve vektörler gönderilmedi"
    fi
    grep '^VOYAGE_API_KEY=' .env | "${SSH[@]}" "$HOST" "cat > $DEST/.env && chmod 600 $DEST/.env"
    rsync -az -e "${SSH[*]}" "docs/$SERVICE.server.service" "$HOST:/etc/systemd/system/$SERVICE.service"
    "${SSH[@]}" "$HOST" "chown -R risale:risale $DEST && su - risale -c 'cd $DEST && ~/.local/bin/uv sync --no-dev --frozen -q' \
        && chown -R risale:risale $DEST && systemctl daemon-reload && systemctl enable -q $SERVICE \
        && systemctl restart $SERVICE && sleep 5 && systemctl is-active $SERVICE && free -m | head -2"
    mv "$SNAPSHOTS/$P-aday-$STAMP" "$SNAPSHOTS/$P-yayin-$STAMP"
    ;;
auth)
    shift
    args=$(printf ' %q' "$@")
    ssh -i "$KEY" -t "$HOST" "su - risale -c 'cd risale-mcp && .venv/bin/risale-mcp auth --server $P$args'" ;;
status|restart)
    "${SSH[@]}" "$HOST" "systemctl $1 $SERVICE; systemctl --no-pager status $SERVICE | head -5" ;;
logs)
    ssh -i "$KEY" -t "$HOST" "journalctl -u $SERVICE -f" ;;
*)
    echo "kullanım: TEFSIR_HOST=root@<adres> $0 kur|gonder|auth …|status|restart|logs"; exit 2 ;;
esac
