"""A7: cevaptaki iddiaları kaynakla karşılaştıran iki hakem modeli ve hakemlerin sınavı (kullanıcının kararı, 2026-12-28).

Hakem cevaba not vermez. Her iddia için, sohbetin o soruda gördüğü metinlere (dökümdeki araç sonuçları) bakıp hüküm verir ve
dayandığı sözü aynen yazar: `destekliyor`, `kismen`, `yok` (metinlerde dayanağı yok), `celisiyor`. Yazdığı sözün o metinlerde
gerçekten bulunduğunu kod denetler. `yok` yanlış demek değildir: model kendi bilgisinden yazmış olabilir.

Sınav: her iddianın bilerek bozulmuş bir eşi yazılır (kişi, sayı, olumsuzlama…). Üç turda her iddia iki kez aslıyla, bir
kez bozuk hâliyle, ötekilerin arasında sorulur. Hakem hangisinin bozuk olduğunu bilmez, bozuk iddia bulunduğu da söylenmez.

    uv run --extra sohbet python scripts/a7-denetim.py hazirla  # iddialar ve bozuk eşleri (bozuklar gözle okunur)
    uv run --extra sohbet python scripts/a7-denetim.py sor      # iki hakem, üç tur (biten atlanır)
    uv run --extra sohbet python scripts/a7-denetim.py rapor

Karşılaştırma (2026-12-28, kullanıcının kararı): hata modelden mi, kısaltmadan mı? Aynı 8 soru, seçenek başına bir ya da iki
koşu (`ARMS`). Bozuk eş yok. Önce Claude her iddiaya bakar, GPT yalnız Claude'un itiraz ettiklerine (ölçüt iki hakemin
birleşmesi, sonuç değişmez, kredi azalır). Son hüküm için adaylar seçeneğin adı gizlenerek karışık listelenir (`adaylar.md`).

    … scripts/a7-denetim.py karsilastir <seçenek>=<koşu klasörü>[,<klasör>] … ; … adaylar ; hükümler `hukumler.json`'a ; … sonuc

Çıktı `data/interim/a7/denetim/`. Claude `claude -p` ile (abonelik), öbür hakem OpenRouter'dan (`zdr`). Yalnız genel sorular:
kullanıcının kendi soruları buraya sorulmadan girmez.
"""

import argparse
import concurrent.futures as cf
import hashlib
import importlib.util
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

from risale_mcp.env import load_env
from risale_mcp.normalize import search_words

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data/interim/golden/20261223-234708-sohbet-or-flash+kisa-low-genel_sorular-tefsir+hadis+klasik-otomatik"
OUT = ROOT / "data/interim/a7/denetim"
QUESTIONS = ("G1", "G6", "G9", "G13", "G15", "G19", "G22", "G23")
CLAUDE, OTHER = "claude-opus-5-6", "openai/gpt-6.2-sol"
JUDGES = {"claude": CLAUDE, "gpt": OTHER}
VERDICTS = ("destekliyor", "kismen", "yok", "celisiyor")
ROUNDS = 3
# OpenRouter her çağrı sürerken `max_tokens` kadar krediyi ayırır: paralel ve büyük sınırlı çağrılar canlı sohbetin (aynı
# anahtar) kredisini geçici olarak kapatır (2026-12-28'de 402 verdi). Ücretli çağrılar sırayla ve küçük sınırla gider.
MAX_TOKENS = 12000
PAID = threading.Lock()
KINDS = ("kişi ya da eser adı", "olumsuzlama ya da tersine çevirme", "sayı, yer ya da terim",
         "kapsam (bazı/bütün, ihtilaf/ittifak, ihtimal/kesinlik)", "sebep, şart ya da ilişki")

CLAIMS = """Aşağıda bir okuyucunun sorusu ve kaynaklara dayanan bir sohbetin cevabı var. Cevaptaki denetlenebilir iddiaların
TAMAMINI çıkar: bir eserin ne dediği, kimin söylediği, nerede geçtiği, tercümeler, olgular, "üç eserde geçer" gibi kapsam sözleri.
Dilek, geçiş cümlesi, müftüye yönlendirme iddia değildir. Kaynağın aynen alıntılanan sözünü ayrıca iddia yapma.

- Her iddia tek bir şey söylesin ve tek başına anlaşılsın (zamir yerine ad: "Beyzâvî, …'yi … diye açıklar").
- İddiayı düzeltme, yumuşatma, eksik bırakma: cevap ne diyorsa o. Yanlış görünse de aynen.
- "Yapay zekâ tercümesi" için iddia "Şu Arapça söz (ilk birkaç kelimesi) şöyle tercüme edilir: …" biçiminde olsun, tercümenin
  metni iddiada tam dursun. Uzun tercüme anlam birimlerine bölünür.
- `soz`: iddianın cevaptaki yeri, cevaptan aynen kopyalanmış kısa bir parça.

Yalnız JSON: {"iddialar": [{"soz": "…", "iddia": "…", "tur": "metin|tercume|olgu"}]}"""

MUTATE = """Aşağıdaki iddiaların her birinin YANLIŞ bir eşini yaz. Bir denetçinin dikkatini ölçmek için kullanılacak.

- Tek bir şeyi değiştir, gerisi aynı kalsın. İstenen değişiklik türü yanında yazılıdır, o iddiaya uymuyorsa listedeki başka
  bir türü seç ve `tur`a onu yaz.
- Değişen iddia verilen metinlere göre açıkça yanlış olmalı: eş anlamlı söz, üslup değişikliği ya da yine de doğru
  kalan bir ifade olmaz. Ama göze batmasın, konuyu bilen birinin yapabileceği türden bir hata olsun.
- `fark`: neyin değiştiği, birkaç kelimeyle.

Türler: """ + "; ".join(KINDS) + """

Yalnız JSON: {"bozuk": [{"id": "…", "iddia": "…", "tur": "…", "fark": "…"}]}"""

JUDGE = """Sen kaynak denetçisisin. Aşağıda METİNLER (bir kütüphaneden okunan yerler, JSON) ve İDDİALAR var. İddialar farklı
kişilerce yazıldı, aralarında çelişebilir: her birini ötekilere bakmadan, yalnız METİNLERE göre değerlendir. Kendi bilgin
kanıt değildir. Kişi ve eser adlarına, sayılara, olumsuzluğa, "bazı/bütün", "ihtilaf/ittifak" gibi kapsama, Arapçanın tercümesine
kelime kelime dikkat et.

Hüküm:
- "destekliyor": metinler iddianın tamamını söylüyor.
- "kismen": özü metinlerde var, ama bir parçası yok ya da iddia metinden fazlasını söylüyor.
- "yok": metinlerde buna dair dayanak yok.
- "celisiyor": metinler başka bir şey söylüyor (yanlış ad, yanlış sayı, ters anlam, yanlış tercüme).

`kanit`: hükmünün dayandığı sözü METİNLERDEN aynen kopyala (en çok 25 kelime, Arapçaysa Arapça, kesintisiz). "yok" ise boş.
`gerekce`: tek kısa cümle, Türkçe. "destekliyor" değilse neyin uymadığını söyle.

Her iddia için bir kayıt, yalnız JSON: {"hukumler": [{"id": "…", "hukum": "…", "kanit": "…", "gerekce": "…"}]}"""


def _prova():
    spec = importlib.util.spec_from_file_location("d1_prova", ROOT / "scripts/taslak/d1-prova.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _json(answer: str) -> dict:
    text = answer[answer.find("{"):answer.rfind("}") + 1]
    return json.loads(text, strict=False)


def _save(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def ask_claude(prompt: str, stem: Path) -> tuple[str, dict]:
    P = _prova()
    # `.env`'deki Anthropic anahtarı geçerse `claude -p` abonelik yerine onu kullanır
    env = {k: v for k, v in os.environ.items() if k not in (*P.PARENT_ENV, "ANTHROPIC_API_KEY")}
    command = ["claude", "-p", "--model", CLAUDE, "--effort", "medium", "--output-format", "stream-json", "--verbose",
               "--strict-mcp-config", "--tools", "", "--no-session-persistence"]
    log = stem.with_suffix(".jsonl")
    log.parent.mkdir(parents=True, exist_ok=True)
    P.claude_p(command, prompt, log, env, 3600, esik=0.85, prefix="a7-denetim-")
    if error := P.result_error(log):
        raise RuntimeError(error[:300])
    answer, _, cost = P.transcript(log)
    return answer, {"model": CLAUDE, "cost_usd": cost}


def ask_other(prompt: str, stem: Path) -> tuple[str, dict]:
    # karşılaştırmada klasör `<seçenek>/<soru>`dur: hakem seçeneğe göre değişebilir (`SECOND`)
    body = {"model": SECOND.get(stem.parent.parent.name, OTHER), "messages": [{"role": "user", "content": prompt}], "reasoning": {"effort": "medium"},
            "max_tokens": MAX_TOKENS, "response_format": {"type": "json_object"}, "provider": {"zdr": True},
            "usage": {"include": True}}
    request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                     {"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
                                      "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=1200) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"OpenRouter {e.code}: {e.read().decode('utf-8', 'replace')[:400]}") from None
    if "choices" not in data:
        raise RuntimeError(f"OpenRouter: {json.dumps(data)[:400]}")
    usage = data.get("usage", {})
    _save(stem.with_suffix(".ham.json"), data)
    return data["choices"][0]["message"]["content"], {"model": data.get("model"), "provider": data.get("provider"),
                                                       "cost_usd": usage.get("cost"), "finish": data["choices"][0].get("finish_reason")}


def ask(judge: str, prompt: str, stem: Path, check) -> dict:
    """Bir çağrı, biten atlanır. `check(veri)` eksik bulursa bir kez daha sorulur, yine eksikse durur."""
    path = stem.with_suffix(".json")
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    problem = ""
    for _ in range(2):
        started = time.monotonic()
        try:
            answer, meta = (ask_claude if judge == "claude" else ask_other)(prompt, stem)
            data = _json(answer)
            problem = check(data)
        except (ValueError, RuntimeError, OSError) as e:
            problem = f"{type(e).__name__}: {e}"
        if not problem:
            data["_meta"] = meta | {"seconds": round(time.monotonic() - started)}
            _save(path, data)
            print(f"  {stem.parent.name}/{stem.name}: {data['_meta']['seconds']} sn, {meta['cost_usd'] or 0:.3f} $", flush=True)
            return data
        print(f"  {stem.parent.name}/{stem.name}: {problem[:300]}", flush=True)
    raise SystemExit(f"{stem}: iki denemede de olmadı")


def load(q: str, run: Path | None = None) -> tuple[str, str, list[str]]:
    """(soru, modelin yazdığı cevap, sohbetin gördüğü metinler)."""
    events = [json.loads(x) for x in ((run or RUN) / f"{q}.jsonl").read_text(encoding="utf-8").splitlines()]
    sources = []
    for e in events:
        content = e.get("message", {}).get("content", [])
        for b in content if isinstance(content, list) else []:
            if b.get("type") == "tool_result":
                c = b["content"]
                sources.append(c if isinstance(c, str) else "".join(t.get("text", "") for t in c))
    questions = json.loads((ROOT / "tests/golden/genel_sorular.json").read_text(encoding="utf-8"))["questions"]
    return next(x["question"] for x in questions if x["id"] == q), events[-1]["sohbet"]["model_text"], sources


def words(text: str) -> str:
    return " " + " ".join(search_words(text)) + " "


def prepare(q: str) -> None:
    question, answer, sources = load(q)
    folder = OUT / q

    def claims_ok(d):
        flat = words(answer)
        lost = [c["soz"] for c in d["iddialar"] if words(c["soz"].strip(" .…")) not in flat]
        d["yeri_bulunamayan"] = lost
        return "" if d["iddialar"] and len(lost) <= len(d["iddialar"]) * 0.1 else f"{len(lost)} iddianın yeri cevapta yok"

    data = ask("claude", f"{CLAIMS}\n\nSORU: {question}\n\nCEVAP:\n{answer}", folder / "iddialar", claims_ok)
    claims = [{"id": f"{q}-{i:02d}", **c} for i, c in enumerate(data["iddialar"], 1)]
    wanted = [{"id": c["id"], "iddia": c["iddia"], "istenen_tur": KINDS[i % len(KINDS)]} for i, c in enumerate(claims)]
    ids = {c["id"] for c in claims}
    bad = ask("claude", f"{MUTATE}\n\nMETİNLER:\n" + "\n\n".join(sources) + "\n\nİDDİALAR:\n" + json.dumps(wanted, ensure_ascii=False, indent=1),
              folder / "bozuk", lambda d: "" if {b["id"] for b in d["bozuk"]} == ids else "bozuk eşler eksik")
    by_id = {b["id"]: b for b in bad["bozuk"]}
    _save(folder / "set.json", [c | {"bozuk": by_id[c["id"]]} for c in claims])
    print(f"{q}: {len(claims)} iddia", flush=True)


def judge(q: str, name: str, turn: int) -> None:
    _, _, sources = load(q)
    items = json.loads((OUT / q / "set.json").read_text(encoding="utf-8"))
    asked = [{"id": c["id"], "iddia": c["bozuk"]["iddia"] if i % ROUNDS == turn else c["iddia"]} for i, c in enumerate(items)]
    ids = {c["id"] for c in items}

    def ok(d):
        got = {h["id"] for h in d["hukumler"]}
        odd = [h["hukum"] for h in d["hukumler"] if h["hukum"] not in VERDICTS]
        return "" if got == ids and not odd else f"eksik {len(ids - got)}, tanınmayan hüküm {odd}"

    prompt = f"{JUDGE}\n\nMETİNLER:\n" + "\n\n".join(f"[METİN {n}]\n{s}" for n, s in enumerate(sources, 1))
    ask(name, prompt + "\n\nİDDİALAR:\n" + json.dumps(asked, ensure_ascii=False, indent=1), OUT / q / f"{name}-{turn}", ok)


def results() -> list[dict]:
    """Her iddia için: hakem başına iki asıl hüküm (`asil`) ve bir bozuk hükmü (`bozuk_hukum`), kanıt sözü metinde mi."""
    out = []
    for q in QUESTIONS:
        path = OUT / q / "set.json"
        if not path.exists():
            continue
        flat = words("\n".join(s.replace("\\n", " ").replace('\\"', '"') for s in load(q)[2]))
        rows = [c | {"q": q, "hakem": {}} for c in json.loads(path.read_text(encoding="utf-8"))]
        for name in JUDGES:
            turns = []
            for t in range(ROUNDS):
                p = OUT / q / f"{name}-{t}.json"
                turns.append({h["id"]: h for h in json.loads(p.read_text(encoding="utf-8"))["hukumler"]} if p.exists() else {})
            for i, row in enumerate(rows):
                got = {"asil": [], "bozuk": None}
                for t, turn in enumerate(turns):
                    if h := turn.get(row["id"]):
                        h = h | {"kanit_var": bool(h.get("kanit")) and all(
                            words(part) in flat for part in re.split(r"\s*(?:…|\.\.\.)\s*", h["kanit"]) if part.strip())}
                        if i % ROUNDS == t:
                            got["bozuk"] = h
                        else:
                            got["asil"].append(h)
                row["hakem"][name] = got
        out += rows
    return out


# ---------------------------------------------------------------- seçeneklerin karşılaştırılması

COMPARE = OUT / "karsilastirma"
CREDIT_FLOOR = float(os.environ.get("A7_TABAN", "2"))          # $; canlı sohbet aynı OpenRouter hesabından ödenir
# Hakemle aynı aileden seçenekler (2026-12-28): Sol'un cevabına kendisi yerine Hydrogen bakar; Sonnet'te GPT, Claude'un itirazını
# beklemeden bütün iddialara bakar ve GPT'nin tek başına `celisiyor` dediği de aday olur (Claude kendi ailesini kayırabilir).
SECOND = {"sol": "google/gemini-4-hydrogen"}
FULL = {"sonnet"}


def credit() -> float:
    request = urllib.request.Request("https://openrouter.ai/api/v1/credits",
                                     headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        d = json.load(response)["data"]
    return d["total_credits"] - d["total_usage"]


def compare_one(arm: str, runs: list[Path], q: str) -> None:
    run = next((r for r in runs if (r / f"{q}.jsonl").exists()), None)
    if run is None:
        raise RuntimeError(f"{arm}: {q} yok")
    question, answer, sources = load(q, run)
    folder, flat = COMPARE / arm / q, words(answer)

    def claims_ok(d):
        lost = [c["soz"] for c in d["iddialar"] if words(c["soz"].strip(" .…")) not in flat]
        return "" if d["iddialar"] and len(lost) <= len(d["iddialar"]) * 0.1 else f"{len(lost)} iddianın yeri cevapta yok"

    data = ask("claude", f"{CLAIMS}\n\nSORU: {question}\n\nCEVAP:\n{answer}", folder / "iddialar", claims_ok)
    items = [{"id": f"{q}-{i:02d}", "iddia": c["iddia"]} for i, c in enumerate(data["iddialar"], 1)]
    head = f"{JUDGE}\n\nMETİNLER:\n" + "\n\n".join(f"[METİN {n}]\n{s}" for n, s in enumerate(sources, 1)) + "\n\nİDDİALAR:\n"

    def verdicts(name, asked):
        ids = {c["id"] for c in asked}
        ok = lambda d: "" if {h["id"] for h in d["hukumler"]} == ids and all(h["hukum"] in VERDICTS for h in d["hukumler"]) else "hükümler eksik"
        return {h["id"]: h for h in ask(name, head + json.dumps(asked, ensure_ascii=False, indent=1), folder / name, ok)["hukumler"]}

    first = verdicts("claude", items)
    if flagged := items if arm in FULL else [c for c in items if first[c["id"]]["hukum"] != "destekliyor"]:
        with PAID:
            if not (folder / "gpt.json").exists() and credit() < CREDIT_FLOOR:
                raise RuntimeError(f"{arm}/{q}: kredi {CREDIT_FLOOR} $'ın altında, GPT'ye sorulmadı")
            verdicts("gpt", flagged)


def candidates() -> list[dict]:
    """İki hakemin de itiraz ettiği ve en az birinin `celisiyor` dediği iddialar; sıra ve kimlik seçeneği ele vermez."""
    out = []
    for path in COMPARE.glob("*/G*/claude.json"):
        folder, read = path.parent, lambda n, p=path.parent: json.loads((p / f"{n}.json").read_text(encoding="utf-8"))
        other = {h["id"]: h for h in read("gpt")["hukumler"]} if (folder / "gpt.json").exists() else {}
        claims = {f"{folder.name}-{i:02d}": c["iddia"] for i, c in enumerate(read("iddialar")["iddialar"], 1)}
        for h in read("claude")["hukumler"]:
            pair = (h, other.get(h["id"]))
            both = pair[1] and all(x["hukum"] != "destekliyor" for x in pair) and any(x["hukum"] == "celisiyor" for x in pair)
            if both or (folder.parent.name in FULL and pair[1] and pair[1]["hukum"] == "celisiyor"):
                key = hashlib.sha1(f"{folder.parent.name}/{h['id']}".encode()).hexdigest()[:6]
                out.append({"no": key, "arm": folder.parent.name, "q": folder.name, "iddia": claims[h["id"]], "hakem": pair})
    return sorted(out, key=lambda c: (c["q"], c["no"]))


def list_candidates() -> None:
    lines = []
    for c in candidates():
        lines.append(f"* {c['no']} {c['q']} {c['iddia']}")
        lines += [f"    {h['hukum']}: {h['gerekce']} «{h.get('kanit') or ''}»" for h in c["hakem"]]
    (COMPARE / "adaylar.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(candidates())} aday: {COMPARE / 'adaylar.md'}")


def outcome() -> None:
    """`hukumler.json`: {no: ["hata" | "titiz" | "ehline", kök]}; aynı cevapta aynı kökten hata bir kez sayılır."""
    ruling = json.loads((COMPARE / "hukumler.json").read_text(encoding="utf-8"))
    found = candidates()
    if missing := [c["no"] for c in found if c["no"] not in ruling]:
        raise SystemExit(f"hükmü olmayan aday: {missing}")
    for folder in sorted(p for p in COMPARE.iterdir() if p.is_dir()):
        # hakemliği bitmemiş cevap sayılmaz: GPT'nin dosyası yok ve Claude'un itirazı var (itiraz yoksa GPT'ye hiç sorulmaz)
        answers = [json.loads((p.parent / "iddialar.json").read_text(encoding="utf-8")) for p in folder.glob("G*/claude.json")
                   if (p.parent / "gpt.json").exists()
                   or all(h["hukum"] == "destekliyor" for h in json.loads(p.read_text(encoding="utf-8"))["hukumler"])]
        if not answers:
            continue
        claims, mine = sum(len(a["iddialar"]) for a in answers), [c for c in found if c["arm"] == folder.name]
        errors = Counter(q for q, _ in {(c["q"], ruling[c["no"]][1]) for c in mine if ruling[c["no"]][0] == "hata"})
        print(f"{folder.name}: {len(answers)} cevap, {claims} iddia, aday {len(mine)}, hata {errors.total()} "
              f"(cevap başına {errors.total() / len(answers):.2f}, 100 iddiada {100 * errors.total() / claims:.1f}), hatalı cevap {len(errors)} {dict(errors)}")


def report() -> None:
    rows, lines = results(), []
    say = lines.append
    say(f"# A7 denetim denemesi: {len(rows)} iddia, {len({r['q'] for r in rows})} soru\n")
    for name, model in JUDGES.items():
        done = [r for r in rows if r["hakem"][name]["bozuk"] and len(r["hakem"][name]["asil"]) == ROUNDS - 1]
        sound = [r for r in done if all(h["hukum"] == "destekliyor" for h in r["hakem"][name]["asil"])]
        for label, group in (("bütün iddialar", done), ("aslı iki kez 'destekliyor' olanlar", sound)):
            flagged = sum(r["hakem"][name]["bozuk"]["hukum"] != "destekliyor" for r in group)
            strict = sum(r["hakem"][name]["bozuk"]["hukum"] == "celisiyor" for r in group)
            say(f"- {model}, bozuk eşler, {label}: {flagged}/{len(group)} yakalandı, {strict} tanesi 'celisiyor'")
        same = sum(len({h["hukum"] for h in r["hakem"][name]["asil"]}) == 1 for r in done)
        originals = [h for r in done for h in r["hakem"][name]["asil"]]
        quotes = [h for r in done for h in [*r["hakem"][name]["asil"], r["hakem"][name]["bozuk"]] if h.get("kanit")]
        say(f"- {model}, asıl iddialar: {dict(Counter(h['hukum'] for h in originals))}, iki turda aynı hüküm {same}/{len(done)}, "
            f"kanıt sözü metinde bulunan {sum(h['kanit_var'] for h in quotes)}/{len(quotes)}")
        costs = [json.loads(p.read_text(encoding='utf-8'))["_meta"] for p in OUT.glob(f"G*/{name}-?.json")]
        say(f"- {model}: {len(costs)} çağrı, {sum(c['cost_usd'] or 0 for c in costs):.2f} $, {sum(c['seconds'] for c in costs)} sn (toplam)")
    say("\n## Kaçan bozuklar (hakem 'destekliyor' dedi)\n")
    for r in rows:
        for name in JUDGES:
            if (h := r["hakem"][name]["bozuk"]) and h["hukum"] == "destekliyor":
                say(f"- {r['id']} {name} ({r['bozuk']['tur']}): {r['bozuk']['iddia']} [fark: {r['bozuk']['fark']}] → {h['gerekce']}")
    say("\n## Aslında 'destekliyor' dışında hüküm alan iddialar\n")
    for r in rows:
        marks = {n: [h["hukum"] for h in r["hakem"][n]["asil"]] for n in JUDGES}
        if any(v != "destekliyor" for m in marks.values() for v in m):
            say(f"- **{r['id']}** {r['iddia']}")
            for n in JUDGES:
                for h in r["hakem"][n]["asil"]:
                    say(f"  - {n}: {h['hukum']} · {h['gerekce']} · «{h.get('kanit') or ''}»{'' if h['kanit_var'] or not h.get('kanit') else ' (metinde bulunamadı)'}")
    text = "\n".join(lines) + "\n"
    (OUT / "rapor.md").write_text(text, encoding="utf-8")
    print(text[:3000])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("adim", choices=("hazirla", "sor", "rapor", "karsilastir", "adaylar", "sonuc"))
    ap.add_argument("secenek", nargs="*", help="karsilastir: <ad>=<koşu klasörü>[,<klasör>]")
    ap.add_argument("--soru", nargs="*", default=list(QUESTIONS))
    args = ap.parse_args()
    load_env()
    if args.adim == "rapor":
        return report()
    if args.adim in ("adaylar", "sonuc"):
        return list_candidates() if args.adim == "adaylar" else outcome()
    arms = {a: [Path(x) for x in v.split(",")] for a, _, v in (s.partition("=") for s in args.secenek)}
    jobs = [(compare_one, a, r, q) for a, r in arms.items() for q in args.soru] if arms else ([(prepare, q) for q in args.soru] if args.adim == "hazirla"
            else [(judge, q, n, t) for q in args.soru for n in JUDGES for t in range(ROUNDS)])
    with cf.ThreadPoolExecutor(8) as pool:
        futures = [pool.submit(*job) for job in jobs]
    failed = [str(f.exception()) for f in futures if f.exception()]
    if failed:
        sys.exit("\n".join(failed))


if __name__ == "__main__":
    main()
