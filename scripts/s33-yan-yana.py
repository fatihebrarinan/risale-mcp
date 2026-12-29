"""S33.2, S33.4: aynı soruya aynı modelin iki istemle verdiği iki cevap, yan yana ve adları gizli.

    uv run python scripts/s33-yan-yana.py <soru seti> <bulgular.json> --cikti data/interim/sohbet/s33.html [--gonder] <koşu> …

Koşular `sohbet olc` klasörleridir, `model.json`'daki `talimat` (`STATES`) hâli söyler. A ve B'nin
yeri karışıktır (sabit tohum, çiftlerin yarısında A ilk hâl). Hangi cevabın hangisi olduğu ve kaynak denetiminin bulguları
(`{"<soru>:<model>:<talimat>": ["…"]}`) "Adları göster"den sonra görünür. `--gonder` lab'a koyar.
"""

import argparse
import html
import importlib.util
import json
import random
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


a7 = _load("a7-okuma")
s12 = a7.s12
STATES = {"hafif": "Bugünkü istem", "serbest": "Yeni istem", "niyet": "Niyet eklenmiş istem",
          "modlu": "Bugünkü hâl (modlu)", "modsuz": "Yeni hâl (modsuz)"}     # S34: koşunun `modsuz` alanı
CSS = """
main{max-width:1200px}h3.model{margin:26px 0 8px;font-size:1.05rem}.cols{--n:2}.vote textarea{min-height:3.2em}
body:not(.acik) .ad{display:none}.ad{font-size:.85rem;color:var(--mut)}.ad strong{color:var(--acc)}.ad ul{margin:4px 0;padding-left:18px}
"""
JS = r"""
let v=JSON.parse(localStorage.getItem(KEY)||'{}');const names={A:'A',B:'B',esit:'eşit'};
function save(){localStorage.setItem(KEY,JSON.stringify(v));tally()}
function tally(){const n=Object.values(v).filter(x=>x.o).length;document.getElementById('tally').textContent=`${n}/${N} karşılaştırma okundu`}
document.querySelectorAll('.vote').forEach(b=>{const q=b.dataset.q,t=b.querySelector('textarea');t.value=(v[q]||{}).n||'';
 const draw=()=>b.querySelectorAll('button').forEach(x=>x.classList.toggle('on',(v[q]||{}).o===x.dataset.v));draw();
 b.querySelectorAll('button').forEach(x=>x.onclick=()=>{v[q]={...(v[q]||{}),o:x.dataset.v};draw();save()});
 t.oninput=()=>{v[q]={...(v[q]||{}),n:t.value};save()}});
document.getElementById('goster').onclick=e=>{const on=document.body.classList.toggle('acik');e.target.textContent=on?'Adları gizle':'Adları göster'};
document.getElementById('kopyala').onclick=async e=>{const s=Object.keys(MAP).filter(q=>v[q]&&(v[q].o||v[q].n))
 .map(q=>`${q}: ${v[q].o==='esit'||!v[q].o?names[v[q].o]||'—':v[q].o+' ('+MAP[q][v[q].o]+')'}${v[q].n?' · '+v[q].n:''}`).join('\n');
 const a=document.getElementById('sonuc');a.hidden=false;a.value=s;a.select();
 try{await navigator.clipboard.writeText(s);e.target.textContent='Kopyalandı'}catch{e.target.textContent='Aşağıdan kopyalayın'}};
tally();
"""


def blocks(text: str) -> str:
    """Alıntı bloğunun önüne ve ardına boş satır: hemen altına tercüme yazılınca `>` düz metin kalıyordu."""
    text = re.sub(r"(?m)^Kaynaklar\n+(?=\[1\])", "**Kaynaklar**\n\n", text)      # liste ayrı blok olsun
    return re.sub(r"(?m)^(>.*)\n(?=[^>\n])", r"\1\n\n", re.sub(r"(?m)^((?!>).+)\n(?=>)", r"\1\n\n", text))


def main() -> None:
    from risale_mcp.sohbet import CHOOSABLE, split_model
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("set", type=Path)
    ap.add_argument("bulgular", type=Path)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--cikti", type=Path, required=True)
    ap.add_argument("--baslik", default="İki istem yan yana")
    ap.add_argument("--gonder", action="store_true")
    args = ap.parse_args()
    questions = json.loads(args.set.read_text(encoding="utf-8"))["questions"]
    findings = json.loads(args.bulgular.read_text(encoding="utf-8"))
    runs: dict[str, dict[str, Path]] = {}
    for run in args.runs:
        meta = json.loads((run / "model.json").read_text(encoding="utf-8"))
        runs.setdefault(split_model(meta["model"])[0], {})[
            ("modsuz" if meta["modsuz"] else "modlu") if "modsuz" in meta else meta["talimat"]] = run
    pairs = len(questions) * len(runs)
    flips = [i % 2 == 0 for i in range(pairs)]
    random.Random(args.cikti.stem).shuffle(flips)
    site, sections, mapping, used = s12._site(), [], {}, set()
    for q in questions:
        parts = []
        for model, states in runs.items():
            if len(states) != 2:
                raise SystemExit(f"{model}: iki hâl de gerekli, bulunan {sorted(states)}")
            label = CHOOSABLE[model][0]
            order = sorted(states, key=list(STATES).index)
            if flips.pop():
                order.reverse()
            key, cols = f"{q['id']} {label}", []
            mapping[key] = {}
            for letter, state in zip("AB", order):
                text, _ = a7.answer(states[state] / f"{q['id']}.jsonl")
                if not text:
                    raise SystemExit(f"cevap yok: {key} {state}")
                mapping[key][letter] = STATES[state]
                fkey = f"{q['id']}:{model}:{state}"
                used.add(fkey)
                notes = findings.get(fkey, [])
                body = "<ul>" + "".join(f"<li>{html.escape(n)}</li>" for n in notes) + "</ul>" if notes else " Kaynak denetiminde hata görülmedi."
                cols.append(f'<div class=col><h3>Cevap {letter}</h3><div class=ad><strong>{STATES[state]}.</strong>{body}</div>'
                            f'<div class=ans>{site.markdown(s12.tidy(blocks(text)))}</div></div>')
            parts.append(f'<h3 class=model>{html.escape(label)}</h3><div class=cols>{"".join(cols)}</div>'
                         f'<div class=vote data-q="{html.escape(key)}"><span>Hangisi daha iyi?</span><button data-v=A>A</button><button data-v=B>B</button>'
                         f'<button data-v=esit>eşit</button><textarea placeholder="Not (isteğe bağlı)"></textarea></div>')
        sections.append(f'<section class=q id="{q["id"]}"><p class=qtext><strong>{html.escape(q["question"])}</strong></p>{"".join(parts)}</section>')
    if unknown := set(findings) - used:
        raise SystemExit(f"bulgular hiçbir cevaba uymuyor: {sorted(unknown)}")
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    args.cikti.write_text(f"""<!doctype html><html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>{html.escape(args.baslik)}</title><style>{s12.CSS}{CSS}</style></head><body><main>
<h1>{html.escape(args.baslik)}</h1><p class=lead>{len(questions)} soru, {len(runs)} model. Her çiftte aynı modelin iki cevabı var.
Yerleri karışık. Önce okuyup seçin, sonra "Adları göster" ile hangisinin hangisi olduğuna ve kaynak denetiminin bulgularına bakın.</p>
<div class=bar><span id=tally></span><button id=goster>Adları göster</button><button id=kopyala>Sonucu kopyala</button></div>
<textarea id=sonuc hidden style="width:100%;height:10em"></textarea>{"".join(sections)}
</main><script>const KEY='s33:{args.cikti.stem}',N={len(mapping)},MAP={json.dumps(mapping, ensure_ascii=False)};{JS}</script></body></html>""",
                          encoding="utf-8")
    print(f"{len(mapping)} çift: {args.cikti}")
    if args.gonder:
        subprocess.run([str(ROOT / "scripts" / "taslak-gonder.sh"), str(args.cikti)], check=True)


if __name__ == "__main__":
    main()
