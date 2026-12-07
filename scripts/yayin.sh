#!/usr/bin/env bash
# Ortak yayın (deploy) akışı (B17, 2026-12-02): birden çok Claude oturumu aynı anda çalışırken deploy'lar karışmasın.
# Bütün gönderimler buradan geçer; deploy.sh, tefsir-sunucu.sh gonder ve taslak-sunucu.sh gonder doğrudan çalışmaz.
#
#   scripts/yayin.sh durum                                    # kilit kimde, son yayınlar, sunucularda hangi commit, birikim
#   scripts/yayin.sh <hedef…> --not "<iş kimliği>" [--bekle] [--deneme]
#   DEPLOY_EXPECT="cite" scripts/yayin.sh risale-kod --not "B16"   # beklenen araç farkı eskisi gibi ortamdan
#
# Hedefler (verildiği sırayla çalışır, biri düşerse durur):
#   risale      deploy.sh                 kod, genel veritabanı ve vektörler, site
#   risale-kod  deploy.sh --code          kod ve site (veri değişmediyse)
#   sohbet      deploy.sh --sohbet        yalnız sohbetin dosyaları (≈10 sn)
#   site        deploy.sh --site          yalnız tanıtım siteleri ve önizleme
#   hadis       deploy.sh --hadis         risale ile birlikte hadis sunucusu ve verisi; hadis-kod: --code --hadis
#   tefsir      tefsir-sunucu.sh gonder   tefsir-kod: … gonder --kod
#   klasik      PROFIL=klasik tefsir-sunucu.sh gonder; klasik-kod
#   taslak      taslak-sunucu.sh gonder   taslak sunucusunun kodu
#
# Kurallar:
# 1. Tek kilit. Bütün worktree'ler ve oturumlar ana kopyadaki data/logs/yayin/kilit'i paylaşır (flock: süreç bitince ya
#    da ölünce kendiliğinden açılır, elle silinmez). Kilit doluysa kimde olduğu yazılır ve çıkılır (kod 75); --bekle
#    sırası gelene kadar bekler.
# 2. Yalnız master'ın commit'i gider. Betik ayrı bir yayın ağacını (.claude/yayin-agaci, ayrık HEAD) kilit alındıktan
#    sonraki master'a getirir ve deploy betiklerini orada çalıştırır: ana kopyadaki commit edilmemiş değişiklikler
#    (başka oturumların yarım işi) gitmez, çalışma ağacının hangi dalda olduğu önemsizdir. Çağıranın HEAD'i master'da
#    değilse (worktree dalı, commit'ler henüz alınmamış) betik durur. Veri (data/) ve anahtarlar (.env, .env.sunucu)
#    git dışıdır: yayın ağacında ana kopyaya bağlantıdır, yani veri ortaktır.
# 3. Geri alma koruması. Gönderilen commit sunucuda `.yayin-kod` (site hedefinde `.yayin-site`) dosyasına yazılır;
#    sunucudaki commit master'ın atası değilse (master'da olmayan bir şey yayında) gönderilmez.
# 4. Günlük: data/logs/yayin/gunluk.tsv (başlangıç, süre, hedef, commit, sonuç, not, çağıran). `durum` okur.
#    --deneme: kilit ve ağaç hazırlanır, sunucu işaretleri okunur, gönderim ve günlük yazılmaz.
#
# Acil durumda kilitsiz ve ağaçsız: YAYIN_ELLE=1 scripts/deploy.sh … (yalnız kullanıcı açıkça isterse).
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
STATE="$MAIN/data/logs/yayin"
LOCK="$STATE/kilit"; INFO="$STATE/kilit.bilgi"; LOG="$STATE/gunluk.tsv"
TREE="$MAIN/.claude/yayin-agaci"
KEY="${RISALE_KEY:-$HOME/.ssh/risale_hetzner}"
SSH=(ssh -i "$KEY" -o BatchMode=yes -o ConnectTimeout=10)
R_HOST="${RISALE_HOST:-root@100.108.174.19}"; R_DEST=/home/risale/risale-mcp
T_HOST="${TEFSIR_HOST:-root@100.98.98.62}";  T_DEST=/home/risale/risale-mcp
S_HOST="${TASLAK_HOST:-root@100.98.98.62}";  S_DEST=/home/taslak/risale-mcp
mkdir -p "$STATE"

# hedef -> çalıştırılacak komut
command_of() {
    case "$1" in
        risale)     echo "scripts/deploy.sh" ;;
        risale-kod) echo "scripts/deploy.sh --code" ;;
        sohbet)     echo "scripts/deploy.sh --sohbet" ;;
        site)       echo "scripts/deploy.sh --site" ;;
        hadis)      echo "scripts/deploy.sh --hadis" ;;
        hadis-kod)  echo "scripts/deploy.sh --code --hadis" ;;
        tefsir)     echo "scripts/tefsir-sunucu.sh gonder" ;;
        tefsir-kod) echo "scripts/tefsir-sunucu.sh gonder --kod" ;;
        klasik)     echo "PROFIL=klasik scripts/tefsir-sunucu.sh gonder" ;;
        klasik-kod) echo "PROFIL=klasik scripts/tefsir-sunucu.sh gonder --kod" ;;
        taslak)     echo "scripts/taslak-sunucu.sh gonder" ;;
        *) return 1 ;;
    esac
}
# hedef -> "makine dizin işaret-dosyası": sunucuda yayında olan commit
marker_of() {
    case "$1" in
        site)                         echo "$R_HOST $R_DEST .yayin-site" ;;
        risale*|sohbet|hadis*)        echo "$R_HOST $R_DEST .yayin-kod" ;;
        tefsir*|klasik*)              echo "$T_HOST $T_DEST .yayin-kod" ;;
        taslak)                       echo "$S_HOST $S_DEST .yayin-kod" ;;
    esac
}
# Tam deploy siteyi de gönderir: onun işareti de güncellenir
also_site() { case "$1" in risale|risale-kod|hadis|hadis-kod) return 0 ;; *) return 1 ;; esac; }

read_marker() {   # makine dizin dosya -> "<sha> <zaman> <hedef>" ya da boş
    "${SSH[@]}" "$1" "cat $2/$3 2>/dev/null || true" 2>/dev/null || echo "?"
}
write_marker() {  # makine dizin dosya hedef
    echo "$SHA $(date -Is) $4" | "${SSH[@]}" "$1" "cat > $2/$3"
}

holder() { [[ -s "$INFO" ]] && sed 's/^/  /' "$INFO" || echo "  (bilgi yok)"; }

status() {
    echo "== kilit"
    if ( exec 9>>"$LOCK"; flock -n 9 ); then echo "  boş"; else echo "  DOLU:"; holder; fi
    echo "== master: $(git -C "$MAIN" log -1 --format='%h %s (%cr)' master)"
    echo "== sunucularda yayında olan"
    local seen="" m host dest file line sha
    for t in risale site tefsir taslak; do
        m=$(marker_of "$t"); read -r host dest file <<<"$m"
        [[ " $seen " == *" $host:$dest:$file "* ]] && continue; seen="$seen $host:$dest:$file"
        line=$(read_marker "$host" "$dest" "$file"); sha=${line%% *}
        case "$t" in risale) label="risale makinesi (risale, hadis, sohbet)" ;; site) label="siteler" ;;
            tefsir) label="tefsir makinesi (tefsir, klasik)" ;; taslak) label="taslak sunucusu" ;; esac
        if [[ "$line" == "?" ]]; then echo "  $label: sunucuya ulaşılamadı"
        elif [[ -z "$line" ]]; then echo "  $label: işaret yok (bu akışla henüz gönderilmedi)"
        elif ! git -C "$MAIN" cat-file -e "$sha^{commit}" 2>/dev/null; then echo "  $label: $line  (bu depoda olmayan commit!)"
        else
            n=$(git -C "$MAIN" rev-list --count "$sha..master")
            echo "  $label: $(git -C "$MAIN" log -1 --format='%h %s' "$sha") — ${line#* }; master $n commit önde"
        fi
    done
    echo "== son yayınlar (data/logs/yayin/gunluk.tsv)"
    if [[ -s "$LOG" ]]; then
        tail -n 12 "$LOG" | awk -F'\t' '{printf "  %s  %-10s %s  %-6s %4ss  %s\n", $1, $3, substr($4,1,7), $5, $2, $6}'
    else echo "  (boş)"; fi
    echo "== birikim (scripts/temizlik.py)"
    python3 "$HERE/scripts/temizlik.py" --ozet 2>/dev/null || echo "  (rapor alınamadı)"
}

# ---- seçenekler
[[ $# -gt 0 ]] || { sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
if [[ "$1" == "durum" ]]; then status; exit 0; fi
TARGETS=(); NOTE=""; WAIT=0; DRY=0
while [[ $# -gt 0 ]]; do
    case "$1" in
        --not) NOTE="${2:-}"; shift ;;
        --bekle) WAIT=1 ;;
        --deneme) DRY=1 ;;
        -*) echo "bilinmeyen seçenek: $1" >&2; exit 2 ;;
        *) command_of "$1" >/dev/null || { echo "bilinmeyen hedef: $1 (scripts/yayin.sh ile listeye bakın)" >&2; exit 2; }
           TARGETS+=("$1") ;;
    esac
    shift
done
[[ ${#TARGETS[@]} -gt 0 ]] || { echo "hedef verilmedi" >&2; exit 2; }
[[ -n "$NOTE" ]] || { echo "--not \"<iş kimliği ya da kısa sebep>\" gerekli: günlükte kimin neyi gönderdiği görünsün" >&2; exit 2; }
CALLER="$HERE ($(git -C "$HERE" rev-parse --abbrev-ref HEAD))"

# ---- çağıranın işi master'da mı
if ! git -C "$HERE" merge-base --is-ancestor HEAD master; then
    echo "Bu çalışma kopyasının commit'leri master'da değil ($CALLER)." >&2
    echo "Yayına yalnız master gider: önce dalı master'a alın (kullanıcıya sorun), sonra yeniden deneyin." >&2
    git -C "$HERE" log --oneline -n 10 master..HEAD | sed 's/^/  /' >&2
    exit 1
fi
dirty=$(git -C "$HERE" status --porcelain --untracked-files=no | cut -c4-)
if [[ -n "$dirty" ]]; then
    echo "uyarı: bu çalışma kopyasındaki commit edilmemiş değişiklikler GİTMEYECEK (yalnız master'ın commit'i gider):"
    head -20 <<<"$dirty" | sed 's/^/  /'
fi

# ---- kilit
exec 9>>"$LOCK"
if ! flock -n 9; then
    if [[ $WAIT == 0 ]]; then
        echo "Yayın kilidi dolu: başka bir gönderim sürüyor." >&2; holder >&2
        echo "Bitmesini bekleyin (scripts/yayin.sh durum) ya da --bekle ile sıraya girin. Kilidi elle açmayın." >&2
        exit 75
    fi
    echo "kilit dolu, sıra bekleniyor:"; holder
    flock 9
fi
trap ': > "$INFO"' EXIT
SHA=$(git -C "$MAIN" rev-parse master)
printf 'başlangıç: %s\nhedefler: %s\nnot: %s\ncommit: %s\nçağıran: %s\npid: %s\n' \
    "$(date '+%F %T')" "${TARGETS[*]}" "$NOTE" "$(git -C "$MAIN" log -1 --format='%h %s' "$SHA")" "$CALLER" "$$" > "$INFO"
echo "gönderilecek: $(git -C "$MAIN" log -1 --format='%h %s' "$SHA")"

# ---- yayın ağacı: master'ın commit'i, veri ve anahtarlar ana kopyaya bağlantı
if [[ ! -e "$TREE/.git" ]]; then
    git -C "$MAIN" worktree prune
    git -C "$MAIN" worktree add -q --detach "$TREE" "$SHA"
    git -C "$MAIN" worktree lock --reason "scripts/yayin.sh yayın ağacı" "$TREE" 2>/dev/null || true
else
    git -C "$TREE" checkout -q --detach -f "$SHA"
    git -C "$TREE" clean -fdq
fi
for entry in "$MAIN"/data/* "$MAIN"/data/.[!.]*; do
    [[ -e "$entry" ]] || continue
    name=$(basename "$entry"); [[ "$name" == README.md ]] && continue
    ln -sfn "$entry" "$TREE/data/$name"
done
find "$TREE/data" -maxdepth 1 -xtype l -delete            # ana kopyada silinmiş olanlar
for f in .env .env.sunucu; do if [[ -e "$MAIN/$f" ]]; then ln -sfn "$MAIN/$f" "$TREE/$f"; fi; done

# ---- hedefler
for t in "${TARGETS[@]}"; do
    cmd=$(command_of "$t"); read -r host dest file <<<"$(marker_of "$t")"
    line=$(read_marker "$host" "$dest" "$file"); srv=${line%% *}
    if [[ "$line" == "?" ]]; then echo "$t: sunucuya ulaşılamadı ($host)" >&2; exit 1; fi
    if [[ -n "$line" ]] && ! { git -C "$MAIN" cat-file -e "$srv^{commit}" 2>/dev/null \
                               && git -C "$MAIN" merge-base --is-ancestor "$srv" "$SHA"; }; then
        echo "$t: sunucudaki commit ($line) master'da yok: gönderilirse onu geri alır. Durdu." >&2
        echo "Kullanıcıya sorun; o commit master'a alınmalı." >&2
        exit 1
    fi
    echo "== $t: $cmd"
    if [[ -n "$srv" && "$srv" != "$SHA" ]]; then
        echo "   yayına girecek commit'ler (sunucuda ${srv:0:7}):"
        git -C "$MAIN" log --oneline -n 15 "$srv..$SHA" | sed 's/^/     /'
    elif [[ -z "$srv" ]]; then echo "   sunucuda işaret yok: bu akışla ilk gönderim"
    else echo "   kod sunucudakiyle aynı commit (${SHA:0:7})"; fi
    start=$(date +%s); stamp=$(date '+%F %T')
    if [[ $DRY == 1 ]]; then
        result=deneme
    elif (cd "$TREE" && export YAYIN_AGACI=1 && eval "$cmd"); then
        write_marker "$host" "$dest" "$file" "$t"
        if also_site "$t"; then write_marker "$R_HOST" "$R_DEST" .yayin-site "$t"; fi
        result=tamam
    else
        result=hata
    fi
    [[ $DRY == 1 ]] || printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$stamp" "$(( $(date +%s) - start ))" "$t" "$SHA" "$result" "$NOTE" "$CALLER" >> "$LOG"
    [[ $result != hata ]] || { echo "$t: gönderim düştü (günlüğe yazıldı)" >&2; exit 1; }
    echo "== $t: $result"
done
