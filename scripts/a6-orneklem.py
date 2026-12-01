"""A6 sonunda kullanıcının okuması (2026-12-01): lemma katmanının isabeti ve Elmalılı'dan örnekler, masada okuma.

    uv run python scripts/a6-orneklem.py           # data/d1/masa/a6-orneklem.html ve data/d1/b3/gorev-a6-orneklem.json
    uv run python scripts/masa-gorev.py ac data/d1/b3/gorev-a6-orneklem.json && scripts/taslak-gonder.sh data/d1/masa/a6-orneklem.html

Lemma: her tefsirden rastgele 6 lemma (genel olmayan): âyetin metni (lemmanın kelimeleri işaretli), lemma, güven, ilk
parçanın başı ve kaç parçalık şerh. Elmalılı: rastgele 12 paragraf (en az bir adres ya da "çözülemedi" taşıyan).
Kararlar masa sunucusuna yazılır (`/api/okuma/<görev>/karar/<yer>`), gizli bir taraf yok.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

from risale_mcp.catalog.tefsir import TEFSIR_WORKS
from risale_mcp.quran import Quran
from risale_mcp.tefsir_lemma import book_lemmas

ROOT = Path(__file__).resolve().parents[1]
GOREV = "a6-orneklem"
PAGE = ROOT / "data" / "d1" / "masa" / f"{GOREV}.html"
TASK = ROOT / "data" / "d1" / "b3" / f"gorev-{GOREV}.json"


def main() -> None:
    quran = Quran.load()
    rnd = random.Random(20261201)
    items = []
    for w in TEFSIR_WORKS:
        if w.slug == "elmalili" or not w.book_path.exists():
            continue
        book = json.loads(w.book_path.read_text(encoding="utf-8"))
        text = {s["id"]: s["text"] for s in book["sentences"]}
        order = {s["id"]: i for i, s in enumerate(book["sentences"])}
        groups = [g for g in book_lemmas(book, quran) if not g.get("genel")]
        for g in rnd.sample(groups, min(6, len(groups))):
            ayah = quran.ayahs[(g["sura"], g["ayah_start"])]
            words = ayah["text_clean"].split()
            mark = set(range(g["word_start"], (g["word_end"] if g["ayah_end"] == g["ayah_start"] else len(words)) + 1))
            first = text[g["first"]]
            items.append({"yer": f"l{len(items) + 1:03d}", "tur": "lemma", "eser": w.title, "yazar": w.author,
                          "id": g["first"], "ref": f"{g['sura']}:{g['ayah_start']}",
                          "ayet": [[x, i in mark] for i, x in enumerate(words, 1)],
                          "lemma": g["text"], "guven": g["guven"],
                          "parca": " ".join(first.split()[:70]) + (" …" if len(first.split()) > 70 else ""),
                          "parcalar": order[g["last"]] - order[g["first"]] + 1})
    elm = json.loads((ROOT / "data" / "library" / "tefsir" / "elmalili.json").read_text(encoding="utf-8"))
    paras = [p for p in elm["paragraphs"] if p["kind"] == "paragraph" and re.search(r"\[(?:Arapça|[^\]]*Sûresi, \d)", p["text"])
             and 40 <= len(p["text"].split()) <= 260]
    for p in rnd.sample(paras, 12):
        items.append({"yer": f"e{len(items) + 1:03d}", "tur": "elmalili", "id": p["id"], "metin": p["text"]})
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(HTML.replace("__DATA__", json.dumps({"gorev": GOREV, "items": items}, ensure_ascii=False)),
                    encoding="utf-8")
    TASK.parent.mkdir(parents=True, exist_ok=True)
    TASK.write_text(json.dumps({
        "id": GOREV, "tur": "tek", "baslik": "A6: tefsirin lemmaları ve Elmalılı (örneklem)",
        "aciklama": "Her tefsirden 6 lemma (âyetin hangi sözü, şerhin başı) ve Elmalılı'dan 12 paragraf (Arapçanın "
                    "yerindeki adresler).", "sayfa": f"/{GOREV}.html",
        "veri": {"yerler": [{"ad": i["yer"], "baslik": i["id"]} for i in items], "dakika": 30}, "kaynak": "A6"},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(PAGE, len(items), "öğe")


HTML = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>A6: tefsirin lemmaları ve Elmalılı</title>
<style>
body{font:16px/1.55 system-ui,sans-serif;max-width:1000px;margin:0 auto;padding:1rem;background:#fafaf7;color:#222}
h1{font-size:1.3rem}h2{font-size:1.1rem;margin-top:2rem}.muted{color:#666;font-size:.9rem}
.item{background:#fff;border:1px solid #ddd;border-radius:8px;padding:1rem;margin:1rem 0}.item.done{border-color:#2b6a53}
.ar{direction:rtl;font:21px/1.9 "Amiri","Scheherazade New","Noto Naskh Arabic",serif}
.ayet b{background:#fbe8a6;font-weight:normal}.lemma{color:#2b6a53}
.btns{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.6rem}
.btns button{padding:.35rem .7rem;border:1px solid #aaa;border-radius:6px;background:#f3f3f3;cursor:pointer}
.btns button.on{background:#2b6a53;color:#fff;border-color:#2b6a53}
textarea{width:100%;margin-top:.5rem;min-height:2.2rem;font:inherit}
.bar{position:sticky;top:0;background:#fafaf7;padding:.5rem 0;border-bottom:1px solid #ddd;display:flex;gap:1rem;align-items:center;flex-wrap:wrap}
.adr{background:#e7f1ec;border-radius:4px;padding:0 .2rem}.cz{background:#f6e3e1;border-radius:4px;padding:0 .2rem}
</style></head><body>
<h1>A6: tefsirin lemmaları ve Elmalılı (örneklem)</h1>
<p class="muted"><b>Lemma</b>: müfessirin şerh etmek için andığı âyet sözü. Program her tefsirin parçalarını âyetin hangi sözünü
açtığına göre gruplandırdı (mekanik; güven: yüksek = baskı sözü ayraçla işaretlemiş, orta = en az iki kelime eşleşiyor,
düşük = tek kelime). Her örnekte âyetin metni (lemmanın kelimeleri sarı), programın bulduğu lemma ve şerhin ilk
parçası var: "Doğru" = şerh gerçekten bu sözle açılıyor ve bu sözü açıklıyor.</p>
<p class="muted"><b>Elmalılı</b>: baskının Arapçası eski bir yazı tipinin kodlarıyla duruyor; metne çözülerek yazılmadı.
Kur'ân'da yeri bulunan Arapçanın yerinde <span class="adr">âyetin adresi</span>, bulunamayanın yerinde
<span class="cz">[Arapça: çözülemedi]</span> var. "Doğru" = Türkçe metin düzgün ve adresler bağlama uyuyor.</p>
<div class="bar"><span id="say"></span><button id="bitir" hidden disabled>Okumayı bitir</button><span id="msg" class="muted"></span></div>
<div id="list"></div>
<script>
const D=__DATA__, DATA=D.items, GOREV=D.gorev, API="/api/", KEY="a6-orneklem-v1";
let st=JSON.parse(localStorage.getItem(KEY)||"{}"), SERVER=false, DONE=false;
const OPTS=[["dogru","Doğru"],["yanlis","Yanlış"],["emin_degilim","Emin değilim"]];
function esc(s){const e=document.createElement("span");e.textContent=s;return e.innerHTML}
function msg(t){const m=document.getElementById("msg");m.textContent=t;setTimeout(()=>m.textContent="",4000)}
function save(d){localStorage.setItem(KEY,JSON.stringify(st));count();
 if(SERVER&&!DONE)fetch(`${API}okuma/${GOREV}/karar/${d.yer}`,{method:"PUT",credentials:"same-origin",
  headers:{"Content-Type":"application/json"},body:JSON.stringify({kimlik:d.id,secim:(st[d.yer]||{}).v||null,not:(st[d.yer]||{}).n||""})})
  .then(r=>{if(!r.ok)msg("Sunucuya kaydedilemedi, tarayıcıda duruyor.")}).catch(()=>msg("Sunucuya kaydedilemedi, tarayıcıda duruyor."))}
function count(){const k=DATA.filter(d=>st[d.yer]&&st[d.yer].v).length;
 document.getElementById("say").textContent=`${DATA.length} örnekten ${k} tanesi değerlendirildi`+(SERVER?(DONE?" · bitti":" · sunucuya kaydediliyor"):"");
 const b=document.getElementById("bitir");b.hidden=!SERVER||DONE;b.disabled=k<DATA.length}
function body(d){
 if(d.tur==="lemma") return `<div class="muted">${esc(d.eser)} (${esc(d.yazar)}) · ${esc(d.ref)} · güven: ${esc(d.guven)} · şerh ${d.parcalar} parça · <code>${esc(d.id)}</code></div>
  <div class="ar ayet">${d.ayet.map(([w,m])=>m?`<b>${esc(w)}</b>`:esc(w)).join(" ")}</div>
  <div>Programın bulduğu lemma: <span class="ar lemma">${esc(d.lemma)}</span></div>
  <div class="ar">${esc(d.parca)}</div>`;
 const t=esc(d.metin).replace(/\\[Arapça: çözülemedi\\]/g,'<span class="cz">[Arapça: çözülemedi]</span>')
  .replace(/\\[([^\\]]*Sûresi, \\d[^\\]]*)\\]/g,'<span class="adr">[$1]</span>');
 return `<div class="muted">Elmalılı · <code>${esc(d.id)}</code></div><div>${t}</div>`}
function render(){const L=document.getElementById("list");L.innerHTML="";let sec="";
 DATA.forEach((d,i)=>{if(d.tur!==sec){sec=d.tur;const h=document.createElement("h2");h.textContent=sec==="lemma"?"1. Lemmalar":"2. Elmalılı";L.appendChild(h)}
  const s=st[d.yer]||{};const box=document.createElement("div");box.className="item"+(s.v?" done":"");
  box.innerHTML=`<b>${i+1}.</b> ${body(d)}<div class="btns">${OPTS.map(([v,t])=>`<button data-v="${v}" class="${s.v===v?"on":""}"${DONE?" disabled":""}>${t}</button>`).join("")}</div>
  <textarea placeholder="Not (isteğe bağlı)"${DONE?" disabled":""}>${esc(s.n||"")}</textarea>`;
  box.querySelectorAll("button").forEach(b=>b.onclick=()=>{st[d.yer]={...(st[d.yer]||{}),v:b.dataset.v};save(d);render()});
  const ta=box.querySelector("textarea");let tm;ta.oninput=()=>{st[d.yer]={...(st[d.yer]||{}),n:ta.value};clearTimeout(tm);tm=setTimeout(()=>save(d),800)};
  L.appendChild(box)});count()}
document.getElementById("bitir").onclick=()=>{const b=document.getElementById("bitir");
 if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Emin misiniz? Bitir";return}
 fetch(`${API}okuma/${GOREV}/bitir`,{method:"POST",credentials:"same-origin"}).then(r=>r.ok?r.json():Promise.reject())
  .then(()=>{DONE=true;render();msg("Okuma bitti.")}).catch(()=>msg("Bitirilemedi, yeniden deneyin."))};
render();
if(location.protocol.startsWith("http"))fetch(`${API}okuma/${GOREV}`,{credentials:"same-origin",cache:"no-store"})
 .then(r=>r.ok?r.json():null).then(t=>{if(!t)return;SERVER=true;DONE=t.durum==="bitti";
  for(const d of DATA){const k=(t.kararlar||{})[d.yer];if(k)st[d.yer]={v:k.secim||undefined,n:k.not||""};else if(st[d.yer])save(d)}
  localStorage.setItem(KEY,JSON.stringify(st));render()}).catch(()=>{});
</script></body></html>"""


if __name__ == "__main__":
    main()
