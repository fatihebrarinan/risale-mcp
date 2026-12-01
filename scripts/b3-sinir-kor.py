"""B3: uzun tefsir cümlelerinin modelle bölünmesi, Haiku ile Sonnet'in kör karşılaştırması (2026-12-01).

    uv run python scripts/b3-sinir-kor.py sec       # 5 eserden 8'er uzun cümle: data/interim/tefsir/b3-kor/ornek.json
    uv run python scripts/b3-sinir-kor.py sor       # iki modele sor (eser başına bir çağrı), cevap-<model>.json
    uv run python scripts/b3-sinir-kor.py sayfa     # mekanik denetim, kör sayfa index.html ve anahtar.json

Model metne dokunmaz: yeni cümlelerin metinde aynen geçen ilk kelimelerini verir, sınır metinde aranır (bulunmayan
atılır). Mekanik denetim (hangi model olursa olsun hatta da kalacak): açık parantez, köşeli ayraç, tırnak ya da âyet
ayracının içine düşen sınır; söz fiilinin iki noktasından (قال: فنقول: قيل:) hemen sonraki sınır (söz fiili sözünden ayrılmasın); 5 kelimeden
kısa parça. Reddedilen sınır sayılır, sayfada gösterilmez. Sayfada iki bölme "A" ve "B" diye durur, hangisinin hangi
model olduğu `anahtar.json`'dadır (sayfaya girmez).
"""
from __future__ import annotations

import argparse
import html
import json
import random
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "interim" / "tefsir" / "b3-kor"
WORKS = ["bursevi", "ebussuud", "razi", "alusi", "taberi"]
MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5"}
BANDS = [(80, 200, 4), (200, 500, 3), (500, 10**6, 1)]       # (en az, en çok kelime, kaç cümle)

ISTEM = """Aşağıda klasik bir tefsirden ({eser}) noktalaması eksik Arapça metin parçaları var; her biri kaynakta tek \
"cümle" sayılmış. Görevin: her parçayı anlamca bağımsız cümlelere ayıracak sınırları bulmak.

Kurallar:
- Metni DEĞİŞTİRME, kelime ekleme ya da çıkarma. Yalnız sınırları ver.
- Bir cümle tam bir düşünceyi bitirdiğinde sınır koy: yeni bir söz ya da nakil (قال، وقيل، حدثنا), yeni bir mesele \
ya da vecih, şiir, âyetin yeni bir kısmının açıklaması.
- Parantez, köşeli ayraç ya da tırnak içini bölme; bir âyet ya da hadis alıntısını, bir isnadı (senet zincirini) \
bölme.
- "فنقول:"، "قال:"، "قلنا:" gibi sözü haber veren ifadeyi söylenen sözden ayırma.
- Bir hükmü gerekçesinden ya da delillerini birbirinden ayırma (لأن، ولأن، فإن ile süren).
- Çok kısa parça yapma (en az ≈8 kelime).

Cevabın yalnız şu JSON olsun: {{"<kimlik>": ["<yeni cümlenin metinde aynen geçen ilk 4 kelimesi>", ...], ...}} \
(ilk cümlenin başını yazma; sırayla; sınır yoksa boş liste).

"""

GOREV = "b3-sinir-kor"
MASA = ROOT / "data" / "d1" / "masa"
GOREV_DOSYA = ROOT / "data" / "d1" / "b3" / f"gorev-{GOREV}.json"
OPEN_CLOSE = {"(": ")", "[": "]", "«": "»", "﴿": "﴾", "{": "}", "“": "”"}


def sec() -> None:
    rnd = random.Random(20261201)
    out = {}
    for w in WORKS:
        book = json.loads((ROOT / "data" / "library" / "tefsir" / f"{w}.json").read_text(encoding="utf-8"))
        pool = [s for s in book["sentences"] if "/mukaddime" not in s["id"]]
        for lo, hi, k in BANDS:
            cands = [s for s in pool if lo < len(s["text"].split()) <= hi]
            for s in rnd.sample(cands, min(k, len(cands))):
                out[s["id"]] = s["text"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ornek.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(out), "cümle;", sum(len(t.split()) for t in out.values()), "kelime")


def sor() -> None:
    ornek = json.loads((OUT / "ornek.json").read_text(encoding="utf-8"))
    for name, model in MODELS.items():
        path = OUT / f"cevap-{name}.json"
        done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"sinirlar": {}, "maliyet": 0.0}
        for w in WORKS:
            ids = [k for k in ornek if k.startswith(w + "/") and k not in done["sinirlar"]]
            if not ids:
                continue
            prompt = ISTEM.format(eser=w) + "".join(f"### {k}\n{ornek[k]}\n\n" for k in ids)
            p = subprocess.run(["claude", "-p", "--model", model, "--tools", "", "--output-format", "json",
                                "--no-session-persistence"], input=prompt, text=True, capture_output=True, timeout=1800)
            r = json.loads(p.stdout)
            text = r.get("result") or ""
            try:
                got = json.loads(text[text.index("{"):text.rindex("}") + 1])
            except ValueError:
                print(f"{name} {w}: JSON yok: {text[:200]}")
                continue
            done["sinirlar"].update({k: got.get(k, []) for k in ids})
            done["maliyet"] += r.get("total_cost_usd") or 0
            path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{name} {w}: {len(ids)} cümle, ≈{r.get('total_cost_usd') or 0:.3f} $", flush=True)


SPEECH_COLON = re.compile(r"(?:^|\s)\S*(?:قال|قالوا|قالت|يقول|يقال|نقول|قلنا|قلت|قيل|قوله)\s*:\s*$")
PAIR_WINDOW = 300          # karakter: kaynakta kapanmamış parantez ve tek düz tırnak var, denetim yereldir


def inside_pair(text: str, i: int) -> bool:
    """Sınır bir parantezin, ayracın ya da tırnağın içinde mi: önünde pencere içinde kapanmamış bir açılış, ardında
    pencere içinde araya yeni açılış girmeden onun kapanışı varsa. Düz tırnakta (") pencerenin önündeki tırnak sayısı
    tekse ve ardında da tırnak varsa."""
    for o, c in OPEN_CLOSE.items():
        lo = text.rfind(o, max(0, i - PAIR_WINDOW), i)
        if lo < 0 or text.find(c, lo, i) >= 0:
            continue
        hi = text.find(c, i, i + PAIR_WINDOW)
        if hi >= 0 and text.find(o, i, hi) < 0:
            return True
    # düz tırnak (Taberî: `قال: " … "`, iki yanı boşluklu): iki noktadan hemen sonraki tırnak açılış, öbürleri kapanış
    quotes = [m.start() for m in re.finditer('"', text[max(0, i - PAIR_WINDOW):i + PAIR_WINDOW])]
    base = max(0, i - PAIR_WINDOW)
    opens = [q + base for q in quotes if text[max(0, q + base - 3):q + base].strip().endswith(":")]
    last_open = max((q for q in opens if q < i), default=None)
    if last_open is None:
        return False
    closes = [q + base for q in quotes if q + base not in opens]
    return not any(last_open < c < i for c in closes) and any(c > i for c in closes)


def cuts_of(text: str, anchors: list[str]) -> tuple[list[int], dict]:
    """Sınırların metindeki yerleri (sırayla) ve sayım: bulunamayan, mekanik denetimin reddettiği."""
    stat = {"onerilen": len(anchors), "bulunamayan": 0, "parantez": 0, "iki_nokta": 0, "kisa": 0}
    pos, raw = 0, []
    for a in anchors:
        i = text.find(a.strip(), pos)
        if i <= 0:
            stat["bulunamayan"] += 1
            continue
        raw.append(i)
        pos = i + 1
    kept = []
    for i in raw:
        before = text[:i]
        if inside_pair(text, i):
            stat["parantez"] += 1
            continue
        if SPEECH_COLON.search(before[-40:]):
            stat["iki_nokta"] += 1
            continue
        kept.append(i)
    final, last = [], 0            # kısa parça: sınır atılır, parça komşusuna katılır
    for i in kept:
        if len(text[last:i].split()) < 5:
            stat["kisa"] += 1
            continue
        final.append(i)
        last = i
    if final and len(text[final[-1]:].split()) < 5:
        final.pop()
        stat["kisa"] += 1
    return final, stat


def parts(text: str, cuts: list[int]) -> list[str]:
    edges = [0, *cuts, len(text)]
    return [text[a:b].strip() for a, b in zip(edges, edges[1:])]


def checked() -> tuple[dict, dict, dict]:
    """Örnekler, her modelin denetimden geçmiş sınırları ({model: {kimlik: [yer]}}) ve denetim sayıları."""
    ornek = json.loads((OUT / "ornek.json").read_text(encoding="utf-8"))
    ans = {n: json.loads((OUT / f"cevap-{n}.json").read_text(encoding="utf-8")) for n in MODELS}
    res, totals = {n: {} for n in MODELS}, {n: {} for n in MODELS}
    for k, text in ornek.items():
        for n in MODELS:
            cuts, st = cuts_of(text, ans[n]["sinirlar"].get(k, []))
            res[n][k] = cuts
            for f, v in st.items():
                totals[n][f] = totals[n].get(f, 0) + v
    return ornek, res, totals


TERCUME_ISTEM = """Aşağıda klasik bir tefsirden ({eser}) Arapça metinler var. Her metin numaralı küçük parçalara \
ayrılmış. Her parçayı, metnin bütününü bağlam olarak gözeterek, sade ve doğru bir Türkçeye çevir. Parçanın \
tercümesi yalnız o parçanın söylediğini taşısın (önceki ya da sonraki parçanın sözünü katma), ama cümle ortasında \
başlayan ya da biten parçayı da anlaşılır kıl ("…" kullanabilirsin). Âyetleri ve hadisleri de çevir. Açıklama ekleme.

Cevabın yalnız şu JSON olsun: {{"<kimlik>": ["<1. parçanın tercümesi>", "<2. parçanın tercümesi>", ...], ...}} \
(parça sayısı aynen korunur).

"""


def tercume() -> None:
    """Tarafsız tercüme: iki modelin sınırlarının birleşimiyle en küçük parçalar, her biri bir kez (Sonnet).
    Sayfada her satırın tercümesi kendi küçük parçalarının tercümelerinin birleşimidir (iki bölmede aynı)."""
    ornek, res, _ = checked()
    path = OUT / "tercume.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"atomlar": {}, "maliyet": 0.0}
    for w in WORKS:
        ids = [k for k in ornek if k.startswith(w + "/")
               and done["atomlar"].get(k, {}).get("cuts") != sorted(set(res["haiku"][k]) | set(res["sonnet"][k]))]
        if not ids:
            continue
        prompt = TERCUME_ISTEM.format(eser=w)
        cuts = {}
        for k in ids:
            cuts[k] = sorted(set(res["haiku"][k]) | set(res["sonnet"][k]))
            prompt += f"### {k}\n" + "".join(f"[{i}] {p}\n" for i, p in enumerate(parts(ornek[k], cuts[k]), 1)) + "\n"
        p = subprocess.run(["claude", "-p", "--model", MODELS["sonnet"], "--tools", "", "--output-format", "json",
                            "--no-session-persistence"], input=prompt, text=True, capture_output=True, timeout=1800)
        r = json.loads(p.stdout)
        text = r.get("result") or ""
        try:
            got = json.loads(text[text.index("{"):text.rindex("}") + 1])
        except ValueError:
            print(f"tercüme {w}: JSON yok: {text[:200]}")
            continue
        for k in ids:
            tr = got.get(k) or []
            if len(tr) != len(cuts[k]) + 1:
                print(f"  {k}: parça sayısı tutmadı ({len(tr)} / {len(cuts[k]) + 1}), atlandı")
                continue
            done["atomlar"][k] = {"cuts": cuts[k], "tr": tr}
        done["maliyet"] += r.get("total_cost_usd") or 0
        path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"tercüme {w}: {len(ids)} cümle, ≈{r.get('total_cost_usd') or 0:.3f} $", flush=True)


def translated(atoms: dict | None, cuts: list[int]) -> list[str] | None:
    """Bir bölmenin her satırının tercümesi: satırın içine düşen küçük parçaların tercümeleri."""
    if not atoms:
        return None
    edges = [0, *atoms["cuts"]]
    out, cur = [], []
    for start, tr in zip(edges, atoms["tr"]):
        if start in cuts and cur:
            out.append(" ".join(cur))
            cur = []
        cur.append(tr)
    out.append(" ".join(cur))
    return out


def sayfa() -> None:
    ornek, res, totals = checked()
    ans = {n: json.loads((OUT / f"cevap-{n}.json").read_text(encoding="utf-8")) for n in MODELS}
    tr = json.loads((OUT / "tercume.json").read_text(encoding="utf-8"))["atomlar"] if (OUT / "tercume.json").exists() else {}
    rnd = random.Random(7)
    key, items = {}, []
    for k, text in ornek.items():
        same = res["haiku"][k] == res["sonnet"][k]
        order = list(MODELS)
        rnd.shuffle(order)
        key[k] = {"A": order[0], "B": order[1]}
        items.append({"id": k, "words": len(text.split()), "same": same,
                      "A": parts(text, res[order[0]][k]), "B": parts(text, res[order[1]][k]),
                      "At": translated(tr.get(k), res[order[0]][k]), "Bt": translated(tr.get(k), res[order[1]][k])})
    (OUT / "anahtar.json").write_text(json.dumps({"anahtar": key, "denetim": totals,
                                                  "maliyet": {n: ans[n]["maliyet"] for n in MODELS}},
                                                 ensure_ascii=False, indent=1), encoding="utf-8")
    for i, it in enumerate(items, 1):
        it["yer"] = f"s{i:02d}"           # sunucudaki karar adresi (kimlikteki "/" yola girmez)
    page = PAGE.replace("__DATA__", json.dumps({"gorev": None, "items": items}, ensure_ascii=False))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    # masa (lab.ayinedar.org › Okumalar): kararlar sunucuda, A/B'nin hangi model olduğu görevin gizlisinde
    MASA.mkdir(parents=True, exist_ok=True)
    (MASA / f"{GOREV}.html").write_text(PAGE.replace("__DATA__", json.dumps({"gorev": GOREV, "items": items},
                                                                            ensure_ascii=False)), encoding="utf-8")
    task = {"id": GOREV, "tur": "ab", "baslik": "Tefsirde uzun cümlelerin bölünmesi: Haiku ile Sonnet (kör A/B)",
            "aciklama": "B3: noktalaması seyrek beş tefsirden 40 uzun cümle, iki modelin bölünüşü yan yana; "
                        "her satırın altında yapay zekâ tercümesi.",
            "sayfa": f"/{GOREV}.html",
            "veri": {"yerler": [{"ad": it["yer"], "baslik": it["id"]} for it in items if not it["same"]],
                     "dakika": 40, "kelime": sum(it["words"] for it in items)},
            "gizli": {it["yer"]: key[it["id"]] for it in items}, "kaynak": "B3"}
    GOREV_DOSYA.parent.mkdir(parents=True, exist_ok=True)
    GOREV_DOSYA.write_text(json.dumps(task, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{OUT / 'index.html'}, {MASA / (GOREV + '.html')}: {len(items)} cümle, "
          f"{sum(not i['same'] for i in items)} farklı, tercümeli {sum(bool(i['At']) for i in items)}")
    for n in MODELS:
        print(n, totals[n], f"≈{ans[n]['maliyet']:.2f} $")


PAGE = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uzun cümlelerin bölünmesi: kör karşılaştırma</title>
<style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:0 auto;padding:1rem;background:#fafaf7;color:#222}
h1{font-size:1.3rem}.muted{color:#666;font-size:.9rem}
.item{background:#fff;border:1px solid #ddd;border-radius:8px;padding:1rem;margin:1.2rem 0}
.item.done{border-color:#2b6a53}.head{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:.6rem}
@media(max-width:800px){.cols{grid-template-columns:1fr}}
.col h3{margin:.2rem 0;font-size:1rem}
ol{direction:rtl;font:20px/1.9 "Amiri","Scheherazade New","Noto Naskh Arabic",serif;padding-right:1.6rem;margin:0}
li{margin:.25rem 0;padding:.1rem .3rem;border-bottom:1px dashed #ddd}
.btns{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.7rem}
.btns button{padding:.35rem .7rem;border:1px solid #aaa;border-radius:6px;background:#f3f3f3;cursor:pointer;font-size:.95rem}
.btns button.on{background:#2b6a53;color:#fff;border-color:#2b6a53}
textarea{width:100%;margin-top:.5rem;min-height:2.2rem;font:inherit}
.bar{position:sticky;top:0;background:#fafaf7;padding:.5rem 0;border-bottom:1px solid #ddd;display:flex;gap:1rem;align-items:center;flex-wrap:wrap}
.same{color:#2b6a53;font-weight:600}
.tr{font:15px/1.45 system-ui,sans-serif;color:#444;text-align:left;margin:.15rem 0 .3rem;padding-left:.4rem;border-left:3px solid #e8c766}
</style></head><body>
<h1>Uzun cümlelerin bölünmesi: kör karşılaştırma</h1>
<p class="muted">Her kutuda bir tefsirden noktalaması eksik uzun bir "cümle" ve onun iki ayrı bölünüşü var (A ve B).
Hangisinin hangi modelden geldiği gizli, her kutuda rastgele. Metin değiştirilmedi, yalnız sınırlar farklı.
Her satır bir parça. Parantez içine, "فنقول:" gibi sözden hemen sonraya düşen sınırlar ve 5 kelimeden kısa parçalar
önceden elendi. Seçimler sunucuya kaydedilir (bağlantı yoksa tarayıcıda durur). Hepsi değerlendirilince
"Okumayı bitir" görünür: o zaman her bölmenin hangi modelden geldiği ve toplam sayım açılır.</p>
<p class="muted"><b>Yapay zekâ tercümesi:</b> her satırın altındaki Türkçe yayımlanmış bir tercüme değildir, bir yapay
zekâ modelinin tercümesidir. İki bölmeyi kayırmasın diye metin iki bölmenin bütün sınırlarından geçen küçük
parçalara ayrılıp her parça bir kez tercüme edildi. Bir satırın tercümesi, içindeki küçük parçaların tercümelerinin
birleşimidir, yani A ile B'de aynı sözler durur.</p>
<div class="bar"><span id="say"></span><button id="bitir" hidden disabled>Okumayı bitir</button><button id="indir">Sonuçları indir</button><span id="msg" class="muted"></span>
<label><input type="checkbox" id="gizle"> Aynı bölünenleri gizle</label></div>
<p id="ozet"></p><div id="list"></div>
<script>
const D=__DATA__, DATA=D.items, GOREV=D.gorev, API="/api/";const KEY="b3-kor-v1";
let st=JSON.parse(localStorage.getItem(KEY)||"{}"), SERVER=false, MAP=null, DONE=false;
const OPTS=[["A","A daha iyi"],["B","B daha iyi"],["esit","İkisi de iyi"],["kotu","İkisi de kötü"]];
const AD={haiku:"Haiku",sonnet:"Sonnet"};
function msg(t){const m=document.getElementById("msg");m.textContent=t;setTimeout(()=>m.textContent="",4000)}
function save(d){localStorage.setItem(KEY,JSON.stringify(st));count();
 if(SERVER&&!DONE)fetch(`${API}okuma/${GOREV}/karar/${d.yer}`,{method:"PUT",credentials:"same-origin",
  headers:{"Content-Type":"application/json"},body:JSON.stringify({kimlik:d.id,secim:(st[d.id]||{}).v||null,not:(st[d.id]||{}).n||""})})
  .then(r=>{if(!r.ok)msg("Sunucuya kaydedilemedi, tarayıcıda duruyor.")}).catch(()=>msg("Sunucuya kaydedilemedi, tarayıcıda duruyor."))}
function count(){const dif=DATA.filter(d=>!d.same),k=dif.filter(d=>st[d.id]&&st[d.id].v).length;
 document.getElementById("say").textContent=`Farklı bölünen ${dif.length} cümleden ${k} tanesi değerlendirildi`+(SERVER?(DONE?" · bitti":" · sunucuya kaydediliyor"):"");
 const b=document.getElementById("bitir");b.hidden=!SERVER||DONE;b.disabled=k<dif.length;
 document.getElementById("ozet").innerHTML=DONE&&MAP?tally():""}
function tally(){const c={haiku:0,sonnet:0,esit:0,kotu:0,yok:0};
 DATA.filter(d=>!d.same).forEach(d=>{const v=(st[d.id]||{}).v,m=MAP[d.yer];if(!v)c.yok++;else if(v==="A"||v==="B")c[m[v]]++;else c[v]++});
 return `<b>Sonuç:</b> Sonnet daha iyi ${c.sonnet} · Haiku daha iyi ${c.haiku} · ikisi de iyi ${c.esit} · ikisi de kötü ${c.kotu}`+(c.yok?` · değerlendirilmeyen ${c.yok}`:"")}
function esc(s){const e=document.createElement("span");e.textContent=s;return e.innerHTML}
function li(p,t,j){return `<li>${esc(p)}${t&&t[j]?`<div class="tr" dir="ltr">${esc(t[j])}</div>`:""}</li>`}
function who(d,l){return DONE&&MAP&&MAP[d.yer]?` · <span class="same">${AD[MAP[d.yer][l]]}</span>`:""}
function render(){const L=document.getElementById("list");L.innerHTML="";const hide=document.getElementById("gizle").checked;
DATA.forEach((d,i)=>{if(hide&&d.same)return;const s=st[d.id]||{};const box=document.createElement("div");
box.className="item"+(s.v?" done":"");
box.innerHTML=`<div class="head"><b>${i+1}. ${esc(d.id)}</b><span class="muted">${d.words} kelime${d.same?' · <span class="same">ikisi aynı bölünmüş</span>':""}</span></div>
<div class="cols"><div class="col"><h3>A (${d.A.length} parça)${who(d,"A")}</h3><ol>${d.A.map((p,j)=>li(p,d.At,j)).join("")}</ol></div>
<div class="col"><h3>B (${d.B.length} parça)${who(d,"B")}</h3><ol>${d.B.map((p,j)=>li(p,d.Bt,j)).join("")}</ol></div></div>
${d.same?"":`<div class="btns">${OPTS.map(([v,t])=>`<button data-v="${v}" class="${s.v===v?"on":""}"${DONE?" disabled":""}>${t}</button>`).join("")}</div>
<textarea placeholder="Not (isteğe bağlı): hangi sınır yanlış, neden"${DONE?" disabled":""}>${esc(s.n||"")}</textarea>`}`;
box.querySelectorAll("button").forEach(b=>b.onclick=()=>{st[d.id]={...(st[d.id]||{}),v:b.dataset.v};save(d);render()});
const ta=box.querySelector("textarea");if(ta){let tm;ta.oninput=()=>{st[d.id]={...(st[d.id]||{}),n:ta.value};clearTimeout(tm);tm=setTimeout(()=>save(d),800)}};
L.appendChild(box)});count()}
document.getElementById("gizle").onchange=render;
document.getElementById("indir").onclick=()=>{const b=new Blob([JSON.stringify(st,null,1)],{type:"application/json"});
const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="b3-kor-sonuc.json";a.click()};
document.getElementById("bitir").onclick=()=>{const b=document.getElementById("bitir");
 if(b.dataset.sure!=="1"){b.dataset.sure="1";b.textContent="Emin misiniz? Bitir";return}
 fetch(`${API}okuma/${GOREV}/bitir`,{method:"POST",credentials:"same-origin"}).then(r=>r.ok?r.json():Promise.reject())
  .then(t=>{DONE=true;MAP=t.gizli||null;render();msg("Okuma bitti, hangi bölmenin hangi modelden geldiği açıldı.")})
  .catch(()=>msg("Bitirilemedi, yeniden deneyin."))};
render();
if(GOREV&&location.protocol.startsWith("http"))fetch(`${API}okuma/${GOREV}`,{credentials:"same-origin",cache:"no-store"})
 .then(r=>r.ok?r.json():null).then(t=>{if(!t)return;SERVER=true;DONE=t.durum==="bitti";MAP=t.gizli||null;
  for(const d of DATA){const k=(t.kararlar||{})[d.yer];if(k)st[d.id]={v:k.secim||undefined,n:k.not||""};else if(st[d.id])save(d)}
  localStorage.setItem(KEY,JSON.stringify(st));render()}).catch(()=>{});
</script></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sec", "sor", "tercume", "sayfa"])
    {"sec": sec, "sor": sor, "tercume": tercume, "sayfa": sayfa}[ap.parse_args().cmd]()
