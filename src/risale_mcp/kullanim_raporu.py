"""S29: sabah kullanım raporu (kullanıcının kararı, 2026-12-17).

Her sabah 08.00'de (Türkiye saati) ana makinedeki zamanlayıcı (`docs/risale-rapor.{service,timer}`) dünün ve son 7
günün özetini kullanıcıya e-postayla gönderir (sohbetin Scaleway hesabıyla, `noreply@ayinedar.org`'dan). Rapor
bugün elle bakılan sayıların (`sayac` raporu, `auth usage`) toplanmış hâlidir: **yeni veri saklanmaz, soru ve
cevap rapora girmez**, yalnız sayılar girer (gizlilik sayfaları bu yüzden değişmez).

Bölümler:
- **Sohbet:** soru (hesaplı ve hesapsız), soran hesap, hesapsız soru, yeni hesap, hatayla biten soru, sayfa açılışı
  (`sayac.visits`, tekil), "Aradığınızı buldunuz mu?" cevapları, gelişler (Instagram, WhatsApp, paylaşılan sayfa) ve
  geri gelme (`sayac.returns`).
- **Kendi kullanımı ayrı:** `RAPOR_HARIC`'teki adreslerin (kullanıcının hesapları) soruları, oyları ve hesapları
  okuyucu sayılarına girmez, ayrı satırda sayılır. Hesapsız girip sorduğu ayrılamaz (hesapsızın kimliği ertesi gün
  silinir), sayfa açılışları da ayrılamaz (sayaç kişi tutmaz).
- **Eklentiler:** dört sunucunun dışarıdan gelen araç çağrısı (`tools/call`, kayıtta kullanıcısız satırlar), yeni
  bağlantı (`initialize`), hatalı çağrı, sohbetin iç erişimle yaptığı çağrılar ayrı sütunda. Açık kipte istekler
  kimliksizdir: kullanıcının kendi eklenti kullanımı ve eklentiyle yapılan denemeler (B16 turları) dışarıdan
  gelenlere karışır, rapor bunu söyler. Günün çağrısı önceki günlerin ortancasının üç katını ve 300'ü aşarsa
  "olağan dışı" diye işaretlenir, en yoğun saatiyle.

Veri yerleri: sohbet ve sayaç `data/sohbet.db`, genel ve hadis eklentileri aynı makinedeki `data/auth.db`. Tefsir ve
klasik ayrı makinededir: oradaki sunucu `GET /kullanim/<anahtar>?gun=N` ile kendi sayılarını JSON verir
(`auth.OpenGate`; anahtar o sunucunun `rapor` adlı iç erişim anahtarıdır ve `/mcp/<anahtar>`'ı açmaz). Adresler
sunucunun ortamında `RAPOR_TEFSIR_URL`, `RAPOR_KLASIK_URL` (`.env.sunucu`, `deploy.sh` gönderir); alıcı
`RAPOR_ALICI`, ayrı tutulan hesaplar `RAPOR_HARIC` (virgülle). Adresler koda ve depoya yazılmaz.

    uv run python -m risale_mcp.kullanim_raporu [--gun 7] [--html dosya] [--gonder]   # sunucuda: scripts/sunucu.sh rapor
"""

from __future__ import annotations

import html
import json
import os
import sqlite3
import statistics
import time
import urllib.request
from datetime import datetime, timedelta

from risale_mcp.sayac import EVENTS, TZ, returns

SERVERS = (("genel", "Risale-i Nur"), ("hadis", "Hadis"), ("tefsir", "Tefsir"), ("klasik", "Klasik"))
REMOTE_SERVERS = ("tefsir", "klasik")          # ayrı makinede; sayıları `/kullanim/<anahtar>`'dan
REPORT_KEY = "rapor"                           # iç erişim anahtarının adı (yalnız `/kullanim/` açar)
MAX_DAYS = 31
SPIKE_FACTOR, SPIKE_MIN = 3, 300               # olağan dışı gün: ortancanın 3 katı ve en az 300 çağrı
ARRIVALS = ("gelis-ig", "gelis-wa", "gelis-paylasim")


def _day(ts: float) -> str:
    return datetime.fromtimestamp(ts, TZ).strftime("%Y-%m-%d")


def report_days(days: int, now: float | None = None) -> list[str]:
    """Raporun günleri: dünden geriye `days` gün (bugün yarım olduğu için girmez), eskiden yeniye."""
    end = datetime.fromtimestamp(time.time() if now is None else now, TZ).date() - timedelta(days=1)
    return [(end - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]


def _start(day: str) -> float:
    return datetime.fromisoformat(day).replace(tzinfo=TZ).timestamp()


# ---------------------------------------------------------------- eklentiler

def mcp_counts(conn: sqlite3.Connection, server: str, days: list[str]) -> dict:
    """Bir eklentinin gün başına sayıları. Dışarıdan gelen: kayıtta kullanıcısı olmayan istek (açık kip); iç
    erişim (`(iç:…)`) ayrı, hata ayıklama adresi ve hesaplı istekler sayılmaz."""
    out = {d: {"calls": 0, "connections": 0, "errors": 0, "internal": 0, "hours": {}} for d in days}
    rows = conn.execute("SELECT ts, user, method, error FROM usage WHERE ts >= ? AND ts < ? "
                        "AND coalesce(server, 'genel') = ? AND method IN ('tools/call', 'initialize')",
                        (_start(days[0]), _start(days[-1]) + 86400, server))
    for ts, user, method, error in rows:
        d = out.get(_day(ts))
        if d is None:
            continue
        if user is None:
            if method == "initialize":
                d["connections"] += 1
            else:
                d["calls"] += 1
                d["errors"] += error is not None
                hour = datetime.fromtimestamp(ts, TZ).hour
                d["hours"][hour] = d["hours"].get(hour, 0) + 1
        elif user.startswith("(iç:") and method == "tools/call":
            d["internal"] += 1
    for d in out.values():
        hours = d.pop("hours")
        d["peak"] = list(max(hours.items(), key=lambda kv: kv[1])) if hours else None
    return out


def remote_counts(url: str, days: int) -> dict:
    with urllib.request.urlopen(f"{url}?gun={days}", timeout=30) as r:
        return json.loads(r.read())["days"]


def spikes(counts: dict) -> list[str]:
    """Olağan dışı günler: çağrısı öbür günlerin ortancasının `SPIKE_FACTOR` katını ve `SPIKE_MIN`'i aşan."""
    out = []
    for day, d in counts.items():
        others = [x["calls"] for k, x in counts.items() if k != day]
        base = statistics.median(others) if others else 0
        if d["calls"] >= SPIKE_MIN and d["calls"] > SPIKE_FACTOR * base:
            out.append(day)
    return out


# ---------------------------------------------------------------- sohbet

def chat_counts(conn: sqlite3.Connection, days: list[str], exclude: set[str]) -> dict:
    """Sohbetin gün başına sayıları; `exclude`'daki hesaplar okuyucu sayılarına girmez, `own`'da sayılır."""
    out = {d: {"questions": 0, "accounts": set(), "guest": 0, "own": 0, "errors": 0, "new": 0,
               "chat_open": 0, "site": 0} for d in days}
    since, until = _start(days[0]), _start(days[-1]) + 86400
    for ts, email, outcome in conn.execute("SELECT ts, email, outcome FROM usage WHERE ts >= ? AND ts < ?",
                                           (since, until)):
        d = out.get(_day(ts))
        if d is None:
            continue
        if email in exclude:
            d["own"] += outcome == "done"
            continue
        if outcome == "error":
            d["errors"] += 1
        if outcome != "done":
            continue
        d["questions"] += 1
        if email and email.startswith("misafir"):
            d["guest"] += 1
        elif email:
            d["accounts"].add(email)
    for created, email in conn.execute("SELECT created, email FROM users WHERE created >= ? AND created < ?",
                                       (since, until)):
        if email not in exclude and _day(created) in out:
            out[_day(created)]["new"] += 1
    for day, page, uniques in conn.execute("SELECT day, page, uniques FROM visits WHERE day >= ? AND day <= ? "
                                           "AND page IN ('cati:*', 'sohbet:acilis')", (days[0], days[-1])):
        out[day]["site" if page == "cati:*" else "chat_open"] = uniques
    for d in out.values():
        d["accounts"] = len(d["accounts"])
    return out


def feedback_counts(conn: sqlite3.Connection, days: list[str], exclude: set[str]) -> dict:
    got = {1: 0, 0: 0, -1: 0}
    for email, vote in conn.execute("SELECT email, vote FROM feedback WHERE ts >= ? AND ts < ?",
                                    (_start(days[0]), _start(days[-1]) + 86400)):
        if email not in exclude and vote in got:
            got[vote] += 1
    return {"evet": got[1], "kısmen": got[0], "hayır": got[-1]}


def arrivals(conn: sqlite3.Connection, days: list[str]) -> dict:
    got = {name: 0 for name in ARRIVALS}
    for page, uniques in conn.execute("SELECT page, uniques FROM visits WHERE day >= ? AND day <= ? AND page IN (" +
                                      ",".join("?" * len(ARRIVALS)) + ")",
                                      (days[0], days[-1], *(f"olay:{n}" for n in ARRIVALS))):
        got[page[5:]] += uniques
    return {EVENTS[n]: v for n, v in got.items()}


# ---------------------------------------------------------------- toplama

def collect(sohbet_db, auth_db, days: int = 7, exclude: set[str] = frozenset(), remote: dict | None = None,
            now: float | None = None) -> dict:
    """Raporun bütün sayıları. `remote`: sunucu -> adres (ayrı makinedeki eklentiler); alınamayan `error` taşır."""
    dates = report_days(days, now)
    exclude = {e.strip().lower() for e in exclude if e.strip()}
    with sqlite3.connect(sohbet_db) as conn:
        conn.executescript("CREATE TABLE IF NOT EXISTS visits (day TEXT, page TEXT, views INTEGER, uniques INTEGER)")
        chat = chat_counts(conn, dates, exclude)
        votes = feedback_counts(conn, dates, exclude)
        came = arrivals(conn, dates)
        back = returns(conn, now, exclude)
    plugins = {}
    with sqlite3.connect(auth_db) as conn:
        for server, _ in SERVERS:
            if server not in REMOTE_SERVERS:
                plugins[server] = mcp_counts(conn, server, dates)
    for server in REMOTE_SERVERS:
        url = (remote or {}).get(server)
        if not url:
            plugins[server] = {"error": f"RAPOR_{server.upper()}_URL tanımlı değil"}
            continue
        try:
            got = remote_counts(url, days)
            plugins[server] = {d: got.get(d, {"calls": 0, "connections": 0, "errors": 0, "internal": 0,
                                              "peak": None}) for d in dates}
        except Exception as e:                  # rapor yine gider; bölüm alınamadığını söyler
            plugins[server] = {"error": f"{type(e).__name__}: {e}"[:200]}
    return {"days": dates, "chat": chat, "votes": votes, "arrivals": came, "returns": back,
            "plugins": plugins, "excluded": len(exclude)}


def remote_payload(conn: sqlite3.Connection, server: str, days: int, now: float | None = None) -> dict:
    """`GET /kullanim/<anahtar>`'ın cevabı (ayrı makinedeki sunucu kendi sayılarını verir)."""
    days = max(1, min(int(days), MAX_DAYS))
    return {"server": server, "days": mcp_counts(conn, server, report_days(days, now))}


# ---------------------------------------------------------------- yazım

def _label(day: str) -> str:
    months = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
    d = datetime.fromisoformat(day)
    return f"{d.day} {months[d.month - 1]}"


def subject(data: dict) -> str:
    y = data["chat"][data["days"][-1]]
    return f"Âyinedâr · {_label(data['days'][-1])}: {y['questions']} soru, {y['accounts']} hesap"


def _tables(data: dict) -> list[tuple[str, list[str], list[list[str]], list[str]]]:
    """(başlık, sütunlar, satırlar, notlar): metin ve HTML aynı tablolardan yazılır."""
    days, chat = data["days"], data["chat"]
    sums = {k: sum(chat[d][k] for d in days) for k in ("questions", "guest", "own", "errors", "new")}
    rows = [[_label(d), str(c["questions"]), str(c["accounts"]), str(c["guest"]), str(c["new"]), str(c["errors"]),
             str(c["chat_open"]), str(c["site"]), str(c["own"])] for d, c in ((d, chat[d]) for d in days)]
    rows.append(["Toplam", str(sums["questions"]), "", str(sums["guest"]), str(sums["new"]), str(sums["errors"]),
                 "", "", str(sums["own"])])
    v = data["votes"]
    notes = [f"\"Aradığınızı buldunuz mu?\": evet {v['evet']}, kısmen {v['kısmen']}, hayır {v['hayır']}",
             "Gelişler (tekil): " + ", ".join(f"{k} {n}" for k, n in data["arrivals"].items())]
    notes += data["returns"].splitlines()
    notes.append(f"Soru ve hesap sayılarına sizin {data['excluded']} hesabınız girmez, \"Sizin\" sütununda sayılır. "
                 "Hesapsız girip sorduğunuz sorular ve sayfa açılışlarınız ayrılamaz.")
    out = [("Sohbet (chat.ayinedar.org)",
            ["Gün", "Soru", "Soran hesap", "Hesapsız soru", "Yeni hesap", "Hatalı", "Sohbet açılış", "Ana site",
             "Sizin"], rows, notes)]
    rows, notes = [], []
    for server, title in SERVERS:
        got = data["plugins"].get(server, {})
        if "error" in got:
            rows.append([title] + ["?"] * 5)
            notes.append(f"{title}: sayılar alınamadı ({got['error']})")
            continue
        last = got[days[-1]]
        rows.append([title, str(last["calls"]), str(sum(got[d]["calls"] for d in days)),
                     str(sum(got[d]["connections"] for d in days)), str(sum(got[d]["errors"] for d in days)),
                     "-" if server == "genel" else str(sum(got[d]["internal"] for d in days))])
        for day in spikes(got):
            peak = got[day]["peak"]
            notes.append(f"Olağan dışı: {title}, {_label(day)} günü {got[day]['calls']} çağrı"
                         + (f" (en yoğun saat {peak[0]:02d}.00, {peak[1]} çağrı)" if peak else ""))
    notes.append("Eklentilerde istekler kimliksiz gelir: sizin kendi kullanımınız ve eklentiyle yapılan denemeler "
                 "dışarıdan gelenlere karışır. \"Sohbetten\" sütunu sohbetin bu kütüphaneyi kullandığı çağrılardır (Risale-i Nur "
                 "sohbetin kendi sürecinde açılır, sayılmaz).")
    out.append((f"Eklentiler (dışarıdan gelen araç çağrısı)",
                ["Eklenti", "Dün", f"{len(days)} gün", "Yeni bağlantı", "Hatalı", "Sohbetten"], rows, notes))
    return out


def render_text(data: dict) -> str:
    lines = [subject(data), f"Son {len(data['days'])} gün: {_label(data['days'][0])} – {_label(data['days'][-1])}", ""]
    for title, head, rows, notes in _tables(data):
        widths = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
        lines += [title, ""]
        for r in [head, *rows]:
            lines.append("  ".join(c.ljust(w) if i == 0 else c.rjust(w) for i, (c, w) in enumerate(zip(r, widths))))
        lines += [""] + [f"- {n.lstrip('- ')}" for n in notes] + [""]
    return "\n".join(lines)


def render_html(data: dict) -> str:
    e = html.escape
    parts = [f"<h2 style=\"font-size:18px\">{e(subject(data))}</h2>",
             f"<p style=\"color:#555\">Son {len(data['days'])} gün: {e(_label(data['days'][0]))} – "
             f"{e(_label(data['days'][-1]))}</p>"]
    cell = "padding:4px 8px;border-bottom:1px solid #ddd"
    for title, head, rows, notes in _tables(data):
        parts.append(f"<h3 style=\"font-size:16px;margin-top:24px\">{e(title)}</h3>")
        parts.append("<table style=\"border-collapse:collapse;font-size:14px\"><tr>" + "".join(
            f"<th style=\"{cell};text-align:{'left' if i == 0 else 'right'}\">{e(h)}</th>" for i, h in enumerate(head))
            + "</tr>")
        for r in rows:
            bold = ";font-weight:bold" if r[0] == "Toplam" else ""
            parts.append("<tr>" + "".join(
                f"<td style=\"{cell};text-align:{'left' if i == 0 else 'right'}{bold}\">{e(c)}</td>"
                for i, c in enumerate(r)) + "</tr>")
        parts.append("</table><ul style=\"font-size:14px;color:#333\">" + "".join(
            f"<li>{e(n.lstrip('- '))}</li>" for n in notes) + "</ul>")
    return ("<!DOCTYPE html><html lang=\"tr\"><body style=\"font-family:sans-serif;color:#222;max-width:760px\">"
            + "".join(parts) + "</body></html>")


# ---------------------------------------------------------------- komut

def _env_list(name: str) -> list[str]:
    return [x.strip().lower() for x in os.environ.get(name, "").split(",") if x.strip()]


def main() -> None:
    import argparse
    from risale_mcp import env, paths
    from risale_mcp.auth import AUTH_DB
    env.load_env()
    ap = argparse.ArgumentParser(description="S29: sabah kullanım raporu")
    ap.add_argument("--gun", type=int, default=7)
    ap.add_argument("--html", help="raporun HTML'ini bu dosyaya da yaz")
    ap.add_argument("--gonder", action="store_true", help="RAPOR_ALICI'ya e-postayla gönder")
    args = ap.parse_args()
    remote = {s: os.environ[f"RAPOR_{s.upper()}_URL"] for s in REMOTE_SERVERS
              if os.environ.get(f"RAPOR_{s.upper()}_URL")}
    data = collect(paths.DATA_DIR / "sohbet.db", AUTH_DB, max(1, min(args.gun, MAX_DAYS)),
                   set(_env_list("RAPOR_HARIC")), remote)
    print(render_text(data))
    page = render_html(data)
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(page)
    if args.gonder:
        from risale_mcp.sohbet_hesap import ScalewayMailer
        to = _env_list("RAPOR_ALICI")
        secret, project = os.environ.get("SCW_SECRET_KEY"), os.environ.get("SCW_PROJECT_ID")
        if not (to and secret and project):
            raise SystemExit("RAPOR_ALICI, SCW_SECRET_KEY ve SCW_PROJECT_ID gerekli")
        mailer = ScalewayMailer(secret, project, os.environ.get("SOHBET_FROM", "noreply@ayinedar.org"),
                                os.environ.get("SOHBET_NAME", "Âyinedâr"))
        for address in to:
            mailer.send(address, subject(data), render_text(data), html=page)
        print(f"gönderildi: {len(to)} alıcı")


if __name__ == "__main__":
    main()
