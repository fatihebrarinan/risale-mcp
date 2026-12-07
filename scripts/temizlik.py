"""Biriken geçici dosyaların raporu ve temizliği (B21, 2026-12-07).

    python3 scripts/temizlik.py            # rapor: neyin silinebileceği, boyutu, neden (hiçbir şey silinmez)
    python3 scripts/temizlik.py sil        # yalnız rapordaki listeyi siler
    python3 scripts/temizlik.py --ozet     # tek satır (`scripts/yayin.sh durum` sonunda gösterir)

Yalnız standart kütüphane (yayin.sh `uv` olmadan çağırır). Hangi worktree'den çalışırsa çalışsın ana kopyaya bakar.

Silinebilir sayılanlar (hepsi yeniden üretilebilir ya da master'da):
- **worktree:** `.claude/worktrees/<ad>`: dalı master'da, commit edilmemiş değişikliği yok, son 24 saatte dokunulmamış,
  içinde çalışan süreç yok. Dalıyla birlikte silinir. Kilitli olsa da (eskimiş kilit) bu şartlarla silinir.
- **dal:** worktree'si olmayan, master'da olan yerel dal. Uzak depodaki kopyasına dokunulmaz.
- **prova veritabanı:** `data/interim/d1-prova/<birim>/*.db`, 7 günden eski (`d1-prova.py hazirla --db-yenile` kurar;
  birimin istem ve rapor dosyaları kalır).
- **araç kaydı:** `data/interim/tool_snapshot/` altında yayın kaydı olmayan (`yayin-`, `hadis-yayin-`, `tefsir-yayin-`,
  `klasik-yayin-` önekli olmayan) ve 7 günden eski kayıt. Yayın kayıtları ve `query_vectors.npz` (ücretli sorgu
  vektörleri) hiç silinmez: deploy son yayın kaydıyla karşılaştırır.
- **eski kopya:** `data/interim/` altında iki kat derinliğe kadar adı `eski`, `*-eski`, `*-once`, `*-oncesi` olan ve
  7 günden eski klasör (büyük bir yeniden kurulumdan önce karşılaştırma için alınmış kopyalar).
- **iş klasörü:** Claude Code arka plan işlerinin `~/.claude/jobs/<iş>/tmp` içeriği: iş bitmiş (`done`, `failed`) ve
  7 günden eskiyse. Süren işin 500 MB'ı aşan klasörü yalnız bilgi olarak gösterilir.

Hiç dokunulmayanlar: `data/` altındaki kalıcı klasörler (`d1`, `links`, `manifest`, `raw`, `library`, `dist`,
`archive`), `.claude/yayin-agaci`, ölçüm raporları (`golden`, `b16` …; `KAYIT.md` onlara gönderme yapar).
`data/archive` yalnız boyutuyla bilgi satırında görünür.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

DAY = 86400
OLD_DAYS = 7
WORKTREE_IDLE = DAY
RELEASE_SNAPSHOT = re.compile(r"^(hadis-|tefsir-|klasik-)?yayin-")
KEEP_SNAPSHOT = {"query_vectors.npz"}
OLD_COPY = re.compile(r"(^eski$|-eski$|-once$|-oncesi$)")
BIG_JOB_TMP = 500 * 1024 * 1024


@dataclass
class Item:
    kind: str
    path: Path
    size: int
    why: str
    branch: str | None = None


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def main_root() -> Path:
    here = Path(__file__).resolve().parent
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=here)
    return Path(common).parent


def size_of(path: Path) -> int:
    if path.is_file() or path.is_symlink():
        return path.lstat().st_size
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_size
            except OSError:
                pass
    return total


def age_days(path: Path, now: float) -> float:
    return (now - path.stat().st_mtime) / DAY


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def is_release_snapshot(name: str) -> bool:
    return bool(RELEASE_SNAPSHOT.match(name)) or name in KEEP_SNAPSHOT


def is_old_copy(name: str) -> bool:
    return bool(OLD_COPY.search(name))


def process_cwds() -> list[Path]:
    cwds = []
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                cwds.append(Path(os.readlink(f"/proc/{pid}/cwd")))
            except OSError:
                pass
    return cwds


def is_ancestor(branch: str, root: Path) -> bool:
    return subprocess.run(["git", "merge-base", "--is-ancestor", branch, "master"], cwd=root).returncode == 0


def worktrees(root: Path, now: float) -> tuple[list[Item], set[str]]:
    """Silinebilir worktree'ler ve worktree'si olan bütün dallar."""
    items, checked_out = [], set()
    entries, cur = [], {}
    for line in git("worktree", "list", "--porcelain", cwd=root).splitlines() + [""]:
        if not line:
            if cur:
                entries.append(cur)
            cur = {}
        else:
            key, _, val = line.partition(" ")
            cur[key] = val
    base = root / ".claude" / "worktrees"
    cwds = process_cwds()
    me = Path.cwd().resolve()
    for e in entries:
        path = Path(e["worktree"])
        branch = e.get("branch", "").removeprefix("refs/heads/") or None
        if branch:
            checked_out.add(branch)
        if path.parent != base or not branch or not path.exists():
            continue
        if me == path or path in me.parents:
            continue
        if not is_ancestor(branch, root):
            continue
        if git("status", "--porcelain", cwd=path):
            continue
        admin = Path(git("rev-parse", "--path-format=absolute", "--git-dir", cwd=path))
        touched = max((p.stat().st_mtime for p in (admin / "index", admin / "HEAD") if p.exists()), default=0)
        if now - touched < WORKTREE_IDLE:
            continue
        if any(c == path or path in c.parents for c in cwds):
            continue
        items.append(Item("worktree", path, size_of(path), f"dalı ({branch}) master'da, temiz", branch))
    return items, checked_out


def branches(root: Path, checked_out: set[str]) -> list[Item]:
    items = []
    for b in git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=root).splitlines():
        if b == "master" or b in checked_out:
            continue
        if is_ancestor(b, root):
            items.append(Item("dal", root / ".git" / "refs" / "heads" / b, 0, "master'da", b))
    return items


def prova_dbs(root: Path, now: float) -> list[Item]:
    base = root / "data" / "interim" / "d1-prova"
    return [Item("prova veritabanı", p, p.stat().st_size, f"{age_days(p, now):.0f} gün")
            for p in sorted(base.glob("*/*.db")) if age_days(p, now) > OLD_DAYS]


def snapshots(root: Path, now: float) -> list[Item]:
    base = root / "data" / "interim" / "tool_snapshot"
    if not base.is_dir():
        return []
    return [Item("araç kaydı", p, size_of(p), f"yayın kaydı değil, {age_days(p, now):.0f} gün")
            for p in sorted(base.iterdir())
            if p.is_dir() and not is_release_snapshot(p.name) and age_days(p, now) > OLD_DAYS]


def old_copies(root: Path, now: float) -> list[Item]:
    base = root / "data" / "interim"
    items = []
    for depth in ("*", "*/*"):
        for p in sorted(base.glob(depth)):
            if (p.is_dir() and is_old_copy(p.name) and "tool_snapshot" not in p.parts
                    and age_days(p, now) > OLD_DAYS):
                items.append(Item("eski kopya", p, size_of(p), f"{age_days(p, now):.0f} gün"))
    return items


def job_tmps(now: float) -> tuple[list[Item], list[str]]:
    items, notes = [], []
    me = os.environ.get("CLAUDE_JOB_DIR")
    for state_file in sorted((Path.home() / ".claude" / "jobs").glob("*/state.json")):
        job = state_file.parent
        tmp = job / "tmp"
        if not tmp.is_dir() or not any(tmp.iterdir()):
            continue
        try:
            state = json.loads(state_file.read_text()).get("state")
        except (OSError, ValueError):
            continue
        size = size_of(tmp)
        finished = state in ("done", "failed") and age_days(state_file, now) > OLD_DAYS
        if finished and str(job) != me:
            items.append(Item("iş klasörü", tmp, size, f"iş {state}, {age_days(state_file, now):.0f} gün"))
        elif size > BIG_JOB_TMP:
            notes.append(f"süren işin geçici klasörü büyük: {tmp} ({human(size)})")
    return items, notes


def collect(root: Path) -> tuple[list[Item], list[str]]:
    now = time.time()
    wts, checked_out = worktrees(root, now)
    jobs, notes = job_tmps(now)
    items = wts + branches(root, checked_out) + prova_dbs(root, now) + snapshots(root, now) + old_copies(root, now) + jobs
    archive = root / "data" / "archive"
    if archive.is_dir():
        notes.append(f"data/archive (silinmez, bilgi): {human(size_of(archive))}")
    return items, notes


def remove(item: Item, root: Path) -> None:
    if item.kind == "worktree":
        git("worktree", "remove", "-f", "-f", str(item.path), cwd=root)
        git("branch", "-D", item.branch, cwd=root)
    elif item.kind == "dal":
        git("branch", "-D", item.branch, cwd=root)
    elif item.kind == "iş klasörü":
        for child in item.path.iterdir():
            if child.is_dir() and not child.is_symlink():
                shutil.rmtree(child)
            else:
                child.unlink()
    elif item.path.is_dir():
        shutil.rmtree(item.path)
    else:
        item.path.unlink()


def label(item: Item, root: Path) -> str:
    if item.kind == "dal":
        return item.branch
    try:
        return str(item.path.relative_to(root))
    except ValueError:
        return str(item.path).replace(str(Path.home()), "~")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("komut", nargs="?", choices=("rapor", "sil"), default="rapor")
    parser.add_argument("--ozet", action="store_true", help="tek satır özet")
    args = parser.parse_args()
    root = main_root()
    items, notes = collect(root)
    total = sum(i.size for i in items)
    if args.ozet:
        if items:
            print(f"  {len(items)} öğe, {human(total)} silinebilir: python3 scripts/temizlik.py")
        else:
            print("  silinecek birikim yok")
        return
    if not items:
        print("Silinecek birikim yok.")
    for kind in dict.fromkeys(i.kind for i in items):
        group = [i for i in items if i.kind == kind]
        print(f"== {kind} ({len(group)}, {human(sum(i.size for i in group))})")
        for i in group:
            print(f"  {human(i.size):>9}  {label(i, root)}  ({i.why})")
    for note in notes:
        print(f"bilgi: {note}")
    if args.komut == "sil":
        for i in items:
            remove(i, root)
        if items:
            git("worktree", "prune", cwd=root)
        print(f"Silindi: {len(items)} öğe, {human(total)}.")
    elif items:
        print(f"Toplam {human(total)}. Silmek için: python3 scripts/temizlik.py sil")


if __name__ == "__main__":
    sys.exit(main())
