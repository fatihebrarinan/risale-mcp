"""A7 ölçmesinin okuma sayfası: her sorunun tek cevabı, altında "iyi, zayıf, başarısız" ve kısa sebep.

    uv run python scripts/a7-okuma.py <soru seti>=<koşu klasörü> … --cikti data/interim/sohbet/a7-okuma.html

Hüküm okuyanındır, sayfada otomatik ölçü gösterilmez (okumayı etkilemesin). İşaretler tarayıcıda saklanır, "Sonucu
kopyala" düz metin verir. Kullanıcının kendi soruları kişiseldir: sayfa git'e girmez, sorulmadan bir yere gönderilmez.
Metnin çizimi `s12-karsilastir.py`'nindir.
"""

import argparse
import html
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("s12", ROOT / "scripts" / "s12-karsilastir.py")
s12 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s12)

CSS = """
body.oku main{max-width:820px}.vote button[data-v=iyi].on{background:#2f6f4f}.vote button[data-v=zayif].on{background:#9a6b00;border-color:#9a6b00}
.vote button[data-v=basarisiz].on{background:#a33;border-color:#a33}.ek{font-size:.85rem;color:var(--mut)}
"""
JS = r"""
let v=JSON.parse(localStorage.getItem(KEY)||'{}');
const names={iyi:'iyi',zayif:'zayıf',basarisiz:'başarısız'};
function save(){localStorage.setItem(KEY,JSON.stringify(v));tally()}
function tally(){const c={iyi:0,zayif:0,basarisiz:0};for(const q in v)if(v[q].o)c[v[q].o]++;
 document.getElementById('tally').textContent=`${c.iyi+c.zayif+c.basarisiz}/${N} okundu: ${c.iyi} iyi, ${c.zayif} zayıf, ${c.basarisiz} başarısız`;
 document.querySelectorAll('.qnav a').forEach(a=>a.classList.toggle('done',!!(v[a.hash.slice(1)]||{}).o))}
document.querySelectorAll('.vote').forEach(b=>{const q=b.dataset.q,t=b.querySelector('textarea');t.value=(v[q]||{}).n||'';
 const draw=()=>b.querySelectorAll('button').forEach(x=>x.classList.toggle('on',(v[q]||{}).o===x.dataset.v));draw();
 b.querySelectorAll('button').forEach(x=>x.onclick=()=>{v[q]={...(v[q]||{}),o:x.dataset.v};draw();save()});
 t.oninput=()=>{v[q]={...(v[q]||{}),n:t.value};save()}});
document.getElementById('kopyala').onclick=async e=>{const s=Object.keys(v).filter(q=>v[q].o||v[q].n).sort()
 .map(q=>`${q}: ${names[v[q].o]||'—'}${v[q].n?' · '+v[q].n:''}`).join('\n');
 const a=document.getElementById('sonuc');a.hidden=false;a.value=s;a.select();
 try{await navigator.clipboard.writeText(s);e.target.textContent='Kopyalandı'}catch{e.target.textContent='Aşağıdan kopyalayın'}};
tally();
"""


def answer(path: Path) -> tuple[str, str]:
    """(cevap, okuma notu): listeler (`:::yerler`) sayfanın ekidir, okunacak cevap değildir."""
    final = next(x for x in map(json.loads, reversed(path.read_text(encoding="utf-8").splitlines())) if x["type"] == "result")
    text = final.get("result") or ""
    text = re.sub(r"^:::yerler\n.*?^:::\s*$", "", text, flags=re.S | re.M)
    notes = re.findall(r"^:::ek (.*?)$", text, flags=re.M)
    text = re.sub(r"^:::ek .*?^:::\s*$", "", text, flags=re.S | re.M)
    return text.strip(), " · ".join(notes)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sets", nargs="+")
    ap.add_argument("--cikti", type=Path, required=True)
    args = ap.parse_args()
    site, sections, ids = s12._site(), [], []
    for pair in args.sets:
        questions, run = map(Path, pair.split("=", 1))
        for q in json.loads(questions.read_text(encoding="utf-8"))["questions"]:
            path = run / f"{q['id']}.jsonl"
            if not path.exists():
                continue
            text, note = answer(path)
            ids.append(q["id"])
            body = site.markdown(s12.tidy(text)) if text else "<p><em>Cevap gelmedi (hata).</em></p>"
            sections.append(
                f'<section class=q id="{q["id"]}"><h2>{q["id"]}</h2><p class=qtext><strong>{html.escape(q["question"])}</strong></p>'
                f'<div class=col><div class=ans>{body}</div>{f"<p class=ek>{html.escape(note)}</p>" if note else ""}</div>'
                f'<div class=vote data-q="{q["id"]}"><button data-v=iyi>iyi</button><button data-v=zayif>zayıf</button>'
                f'<button data-v=basarisiz>başarısız</button><textarea placeholder="Sebep, bir cümle"></textarea></div></section>')
    nav = "".join(f'<a href="#{i}">{i}</a>' for i in ids)
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    args.cikti.write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>A7 okuma</title><style>{s12.CSS}{CSS}</style></head><body class=oku><main>
<h1>Hangi cevap zayıf, neden?</h1><p class=lead>Bugünkü özlü sohbetin {len(ids)} cevabı. Okuyucu gibi okuyun: soruma cevap aldım mı,
bir şey eksik ya da yanlış mı? Zayıf ya da başarısızsa bir cümleyle sebebini yazın.</p>
<div class=bar><span id=tally></span><button id=kopyala>Sonucu kopyala</button></div>
<textarea id=sonuc hidden style="width:100%;height:10em"></textarea><nav class=qnav>{nav}</nav>{"".join(sections)}
</main><script>const KEY='a7-okuma:{args.cikti.stem}',N={len(ids)};{JS}</script></body></html>""", encoding="utf-8")
    print(f"{len(ids)} cevap: {args.cikti}")


if __name__ == "__main__":
    main()
