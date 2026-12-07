import importlib.util
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("temizlik", ROOT / "scripts" / "temizlik.py")
temizlik = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(temizlik)

OLD = time.time() - 30 * 86400


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def age(path):
    os.utime(path, (OLD, OLD))


def make_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "master")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "ilk")
    return repo


def test_names():
    assert temizlik.is_release_snapshot("yayin-20261207-120000")
    assert temizlik.is_release_snapshot("tefsir-yayin-20261207-120000")
    assert temizlik.is_release_snapshot("query_vectors.npz")
    assert not temizlik.is_release_snapshot("aday-20261207-120000")
    assert not temizlik.is_release_snapshot("b18-once-genel")
    assert temizlik.is_old_copy("eski")
    assert temizlik.is_old_copy("b20-k21-eski")
    assert temizlik.is_old_copy("tefsir-once")
    assert temizlik.is_old_copy("tefsir-a6-oncesi")
    assert not temizlik.is_old_copy("once-sonra")
    assert not temizlik.is_old_copy("eskisehir")


def test_branches_and_worktrees(tmp_path):
    repo = make_repo(tmp_path)
    git(repo, "branch", "birlesmis")
    git(repo, "branch", "acik")
    git(repo, "checkout", "-q", "acik")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "yeni")
    git(repo, "checkout", "-q", "master")
    base = repo / ".claude" / "worktrees"
    git(repo, "worktree", "add", "-q", "-b", "wt-eski", str(base / "eski-is"))
    git(repo, "worktree", "add", "-q", "-b", "wt-taze", str(base / "taze-is"))
    admin = repo / ".git" / "worktrees" / "eski-is"
    for name in ("index", "HEAD"):
        age(admin / name)
    now = time.time()
    wts, checked_out = temizlik.worktrees(repo, now)
    assert [i.branch for i in wts] == ["wt-eski"]          # taze olan son 24 saatte dokunulmuş
    names = [i.branch for i in temizlik.branches(repo, checked_out)]
    assert names == ["birlesmis"]                           # "acik" master'da değil, worktree dalları ayrı sayılır


def test_data(tmp_path):
    root = tmp_path
    interim = root / "data" / "interim"
    db = interim / "d1-prova" / "13" / "risale.db"
    db.parent.mkdir(parents=True)
    db.write_bytes(b"x" * 10)
    (interim / "d1-prova" / "13" / "istem.md").write_text("i")
    new_db = interim / "d1-prova" / "34" / "tefsir.db"
    new_db.parent.mkdir(parents=True)
    new_db.write_bytes(b"x")
    age(db)
    snaps = interim / "tool_snapshot"
    for name in ("yayin-20261101-000000", "aday-20261101-000000", "deneme-x", "b20-genel"):
        (snaps / name).mkdir(parents=True)
        if name != "b20-genel":
            age(snaps / name)
    (snaps / "query_vectors.npz").write_bytes(b"v")
    age(snaps / "query_vectors.npz")
    for rel in ("b18-2/eski", "b20-k21-eski", "golden/yorum", "taze-eski"):
        (interim / rel).mkdir(parents=True)
        if rel != "taze-eski":
            age(interim / rel)
    now = time.time()
    assert [p.path for p in temizlik.prova_dbs(root, now)] == [db]
    assert [p.path.name for p in temizlik.snapshots(root, now)] == ["aday-20261101-000000", "deneme-x"]
    assert sorted(p.path.name for p in temizlik.old_copies(root, now)) == ["b20-k21-eski", "eski"]


def test_job_tmps(tmp_path, monkeypatch):
    monkeypatch.setattr(temizlik.Path, "home", lambda: tmp_path)
    monkeypatch.delenv("CLAUDE_JOB_DIR", raising=False)
    jobs = tmp_path / ".claude" / "jobs"
    for name, state in (("bitti", "done"), ("suruyor", "working")):
        (jobs / name / "tmp").mkdir(parents=True)
        (jobs / name / "tmp" / "f").write_text("x")
        (jobs / name / "state.json").write_text(json.dumps({"state": state}))
        age(jobs / name / "state.json")
    items, _ = temizlik.job_tmps(time.time())
    assert [i.path.parent.name for i in items] == ["bitti"]
    temizlik.remove(items[0], tmp_path)
    assert (jobs / "bitti" / "tmp").is_dir() and not any((jobs / "bitti" / "tmp").iterdir())
