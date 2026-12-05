"""D17.3: aynı konuşmalara sohbetin farklı hâllerinin cevapları, yan yana okuma sayfası.

    uv run python scripts/d17-karsilastir.py <ad>=<dene klasörü> [<ad>=<dene klasörü> …] [--cikti …] [--gonder]

Her klasör `sohbet dene` dökümüdür (`data/interim/sohbet/dene/<zaman>-<model>-<set>/`). Sayfa her konuşmayı tur tur
gösterir: soru, her hâlin cevabı (okuyucunun gördüğü Markdown, Kaynaklar), süre, çıktı tokenı, maliyet, araçlar ve
atıf denetiminin sorunları (doğrulanamayan, düşen işaret, sızan kimlik). Görünüş ve tercih düğmeleri S12.1'in
sayfasından (`scripts/s12-karsilastir.py`): "adları gizle" kipi, tercihler tarayıcıda saklanır ve indirilir.
Ölçü kullanıcının yan yana okumasıdır, hakem model yok. `--gonder` girişli taslak bölümüne koyar.
"""

import argparse
import html
import importlib.util
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

from risale_mcp.paths import INTERIM_DIR, ROOT

OUT = INTERIM_DIR / "sohbet" / "d17-yan-yana.html"    # taslak-gonder.sh yalnız bazı klasörleri kabul eder


def _s12():
    spec = importlib.util.spec_from_file_location("s12", ROOT / "scripts" / "s12-karsilastir.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S12 = _s12()
# Gizli kipte düğmeler sütunun harfiyle ("Cevap A"); indirilen dosya her sorunun harf -> hâl eşlemesini taşır
# (kullanıcının isteği, 2026-12-05: S12'nin sayfasında düğmelerin hepsi "bu" yazıyordu)
EXTRA_JS = r"""
function letters(){const m={};document.querySelectorAll('.cols').forEach(cols=>{const q=cols.dataset.q;m[q]={};
  [...cols.children].forEach((el,k)=>{m[q]['ABCDEF'[k]]=DATA.names['m'+el.dataset.i];});});return m;}
function labelButtons(){const blind=document.body.classList.contains('blind');
  document.querySelectorAll('.cols').forEach(cols=>{const box=document.querySelector(`.vote[data-q="${cols.dataset.q}"]`);
    if(!box) return; [...cols.children].forEach((el,k)=>{const b=box.querySelector(`button[data-v="m${el.dataset.i}"]`);
      if(b) b.textContent = blind ? 'Cevap '+'ABCDEF'[k] : DATA.names['m'+el.dataset.i];});});}
document.getElementById('blind').addEventListener('change', labelButtons);
document.getElementById('export').onclick=()=>{
  const out={page:DATA.id,names:DATA.names,blind:document.body.classList.contains('blind'),letters:letters(),votes};
  const blob=new Blob([JSON.stringify(out,null,1)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='d17-tercihler.json';a.click();};
labelButtons();
"""
KIP_TOOLS = {"hadith_file": "hadis çalışması", "verse_file": "âyet çalışması", "survey": "konu taraması"}


def load(run_dir: Path) -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(run_dir.glob("*.json"))}


def problems(turn: dict) -> int:
    c = turn.get("checks") or {}
    return sum(c.get(k, 0) for k in ("unverified", "dropped", "leaks")) + sum(
        bool(s.get("problem")) for s in turn.get("sources") or [])


def answer_html(site, turn: dict) -> str:
    if turn.get("error"):
        return f"<p><em>Hata: {html.escape(turn['error'])}</em></p>"
    text = re.sub(r"^:::\w+\n.*?^:::$", "*[Sayfanın eklediği liste]*", turn.get("markdown") or "",
                  flags=re.M | re.S)
    body = site.markdown(S12.tidy(text)) if text.strip() else "<p><em>Cevap yok.</em></p>"
    sources = turn.get("sources") or []
    if sources:
        items = "".join(f"<li>[{s['n']}] {html.escape(s.get('cite_as') or s['id'])}"
                        + (f" <strong>⚠ {html.escape(s['problem'])}</strong>" if s.get("problem") else "") + "</li>"
                        for s in sources)
        body += f"<p><strong>Kaynaklar</strong></p><ul>{items}</ul>"
    return body


def metrics(turn: dict) -> str:
    u = turn["usage"]
    kip = [KIP_TOOLS[c["tool"]] for c in turn["calls"] if c["tool"] in KIP_TOOLS]
    bad = problems(turn)
    parts = [f"<span>{turn['seconds']:.0f} sn</span>", f"<span>{u['output']} token</span>",
             f"<span>{u['cost']:.4f} $</span>", f"<span>{u['tools']} araç, {u['rounds']} tur</span>",
             f"<span{' class=bad' if bad else ''}>atıf sorunu {bad}</span>"]
    if kip:
        parts.append(f"<span class=warn>{kip[0]}</span>")
    return "".join(parts)


def calls_html(turn: dict) -> str:
    rows = "".join(f"<li>{html.escape(c['tool'])}({html.escape(json.dumps(c['input'], ensure_ascii=False)[:160])})"
                   + (" ✗" if c["is_error"] else "") + "</li>" for c in turn["calls"])
    return f"<details class=calls><summary>Araç çağrıları</summary><ol>{rows}</ol></details>"


def summary_rows(runs: list[tuple[str, dict]]) -> str:
    rows = []
    for label, convs in runs:
        turns = [t for c in convs.values() for t in c["turns"]]
        if not turns:
            continue
        secs = [t["seconds"] for t in turns]
        rows.append(
            f"<tr><td>{html.escape(label)}</td><td class=n>{len(turns)}</td>"
            f"<td class=n>{statistics.median(secs):.0f} sn</td>"
            f"<td class=n>{sorted(secs)[int(0.9 * (len(secs) - 1))]:.0f} sn</td>"
            f"<td class=n>{statistics.mean(t['usage']['output'] for t in turns):.0f}</td>"
            f"<td class=n>{statistics.mean(t['usage']['tools'] for t in turns):.1f}</td>"
            f"<td class=n>{sum(t['usage']['cost'] for t in turns):.3f} $</td>"
            f"<td class=n>{sum(problems(t) for t in turns)}</td>"
            f"<td class=n>{sum(bool(t.get('error')) for t in turns)}</td></tr>")
    return "".join(rows)


def page(runs: list[tuple[str, dict]], title: str) -> str:
    site = S12._site()
    names = list(dict.fromkeys(n for _, convs in runs for n in convs))
    sections, nav = [], []
    for name in names:
        n_turns = max(len(convs.get(name, {}).get("turns", [])) for _, convs in runs)
        for i in range(n_turns):
            qid = f"{name}-{i + 1}"
            question = next(convs[name]["turns"][i]["question"] for _, convs in runs
                            if name in convs and len(convs[name]["turns"]) > i)
            cols = []
            for k, (label, convs) in enumerate(runs):
                turns = convs.get(name, {}).get("turns", [])
                if len(turns) <= i:
                    body, mets, calls = "<p><em>Bu turda cevap yok.</em></p>", "", ""
                else:
                    body, mets, calls = answer_html(site, turns[i]), metrics(turns[i]), calls_html(turns[i])
                cols.append(f'<div class=col data-i="{k}"><h3><span class=real>{html.escape(label)}</span>'
                            f'<span class=alias></span></h3><div class=metrics>{mets}</div>'
                            f'<div class=ans>{body}</div>{calls}</div>')
            buttons = "".join(f'<button data-v="m{k}">{html.escape(label)}</button>'
                              for k, (label, _) in enumerate(runs))
            earlier = "" if i == 0 else f"<p class=lead>Konuşmanın {i + 1}. sorusu (önceki turlar yukarıda).</p>"
            sections.append(
                f'<section class=q id="{qid}"><h2>{html.escape(name)} · {i + 1}</h2>{earlier}'
                f'<p class=qtext><strong>Soru:</strong> {html.escape(question)}</p>'
                f'<div class=cols data-q="{qid}" style="--n:{len(runs)}">{"".join(cols)}</div>'
                f'<div class=vote data-q="{qid}"><span>Hangisi daha iyi?</span>{buttons}'
                f'<button data-v="esit">eşit</button><button data-v="hicbiri">hiçbiri iyi değil</button>'
                f'<textarea placeholder="Notunuz (isteğe bağlı)"></textarea></div></section>')
            nav.append(f'<a href="#{qid}">{html.escape(qid)}</a>')
    data = {"id": "d17-" + "-".join(label for label, _ in runs), "names": {f"m{k}": l for k, (l, _) in enumerate(runs)}}
    js = S12.JS.replace("risale-s12-oylar:", "risale-d17-oylar:") + EXTRA_JS
    return f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>{html.escape(title)}</title><style>{S12.CSS}</style></head><body>
<header class=top><h1>{html.escape(title)}</h1>
<p class=lead>Sohbetin aynı konuşmalara farklı hâllerdeki cevapları (genel sayfa, Otomatik, bütün kütüphaneler açık;
Haiku 5.5). Devam soruları sayfadaki gibi önceki cevaplarla birlikte soruldu. Ölçüler otomatiktir: süre, modelin
yazdığı token, maliyet, araç sayısı ve atıf denetiminin bulduğu sorunlar; turuncu etiket Otomatik'in seçtiği kiptir.
Asıl ölçü sizin okumanız: her sorunun altında hangisini daha iyi bulduğunuzu işaretleyin; tercihleriniz bu
tarayıcıda saklanır.</p></header>
<main>
<table class=sum><thead><tr><th>Hâl</th><th>Cevap</th><th>Süre (medyan)</th><th>Süre (%90)</th>
<th>Çıktı tokenı (ort.)</th><th>Araç (ort.)</th><th>Maliyet (toplam)</th><th>Atıf sorunu</th><th>Hata</th></tr></thead>
<tbody>{summary_rows(runs)}</tbody></table>
<div class=bar><label><input type=checkbox id=blind> Adları gizle (sütunlar karışık sırayla A, B…)</label>
<span id=tally></span><button id=export>Tercihleri indir</button></div>
<nav class=qnav>{"".join(nav)}</nav>
{"".join(sections)}
</main><script>const DATA={json.dumps(data, ensure_ascii=False)};{js}</script></body></html>"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", help="<ad>=<dene klasörü>")
    ap.add_argument("--baslik", default="D17 · Sohbetin hâlleri yan yana")
    ap.add_argument("--cikti", type=Path, default=OUT)
    ap.add_argument("--gonder", action="store_true")
    args = ap.parse_args()
    runs = []
    for spec in args.runs:
        label, _, path = spec.partition("=")
        run_dir = Path(path)
        if not run_dir.is_dir():
            sys.exit(f"yok: {run_dir}")
        runs.append((label, load(run_dir)))
        print(f"{label}: {len(runs[-1][1])} konuşma ({run_dir.name})")
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    args.cikti.write_text(page(runs, args.baslik), encoding="utf-8")
    print(f"sayfa: {args.cikti}")
    if args.gonder:
        subprocess.run([str(ROOT / "scripts" / "taslak-gonder.sh"), str(args.cikti)], check=True)


if __name__ == "__main__":
    main()
