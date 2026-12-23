"""S30.1: aynı cevabın iki çizimi yan yana: solda sitenin kendisi, sağda yalnız `/api/v1`'in bloklarından çizilen ekran.

    uv run --extra sohbet --with playwright python scripts/s30-yan-yana.py <cevaplar.json> [--cikti data/interim/sohbet/s30-yan-yana.html]

Girdi `{question, markdown, sources, lang?}` listesidir (`sohbet olc` çıktıları, `s30-blok-denetim` ile aynı kayıtlar).
Cevaplar geçici bir veritabanına konuşma olarak konur, yerel sunucu iki yoldan da aynı kaydı verir; model çağrılmaz.
Sağdaki çizici (`CIZICI`) bloktan başka bir şey okumaz: markdown bilmez, telefonda ne kadar az iş kalacağını da gösterir.
İkisi de telefon genişliğinde (390) görüntüdür, sayfa tek dosyadır, dışarıya istek atmaz.
"""
import argparse
import asyncio
import base64
import html
import json
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROWSER = "/usr/bin/brave-browser"
PORT = 8124
WHO = "yan-yana@example.com"

CIZICI = r"""<!doctype html><html lang="tr"><meta charset="utf-8"><link rel="stylesheet" href="/static/tasarim/ayinedar.css"><style>
body{margin:0;background:var(--ay-bg);color:var(--ay-text);font:400 17px/1.7 var(--ay-font-metin)}
#ekran{padding:16px;width:358px} p,.q>div,.tr,li{white-space:pre-line}
.soru{margin:0 0 18px auto;width:fit-content;max-width:85%;background:var(--ay-mark);border-radius:14px 14px 2px 14px;padding:8px 14px;font-size:16px;line-height:1.5}
h2{font:600 17px/1.4 var(--ay-font-arayuz);margin:22px 0 6px} p{margin:10px 0}
.q{margin:14px 0;background:var(--ay-card);border:1px solid var(--ay-line);border-radius:10px;padding:10px 14px}
.q .k{font:500 12px/1.3 var(--ay-font-arayuz);color:var(--ay-muted);margin-bottom:4px}
.q.bad .k{color:var(--ay-bad)}
.arabic,.quran{direction:rtl;text-align:right;font-size:23px;line-height:1.95;font-family:var(--ay-font-arapca)}
.quran{font-family:var(--ay-font-kuran);font-size:25px;line-height:2.05}
.tr{border-top:1px solid var(--ay-line);margin-top:8px;padding-top:8px;font-size:16px}
.tr b{display:block;font:500 12px/1.3 var(--ay-font-arayuz);color:var(--ay-muted)}
.ar{font-family:var(--ay-font-arapca);font-size:1.25em;unicode-bidi:isolate}
.ref{font:600 11px/1 var(--ay-font-arayuz);color:var(--ay-primary);vertical-align:super;padding:0 2px;direction:ltr;unicode-bidi:isolate}
.kutu{border:1px solid var(--ay-line);border-radius:10px;padding:8px 14px;margin:12px 0;font-size:15px;line-height:1.55}
.kutu>.bas{font:600 14px/1.4 var(--ay-font-arayuz)} .kucuk{font-size:13px;color:var(--ay-muted);font-family:var(--ay-font-arayuz)}
.kaynak h4{font:600 13px/1.4 var(--ay-font-arayuz);margin:12px 0 2px} .kaynak div{display:flex;gap:8px;font-size:15px;line-height:1.5}
.kaynak i{font:600 13px/1.7 var(--ay-font-arayuz);color:var(--ay-primary)} ul,ol{padding-left:22px;margin:8px 0}
</style><div id="ekran"></div><script>
const LAYER={risale:"Risale-i Nur",kuran:"Kur'ân-ı Kerîm",hadis:"Hadis",tefsir:"Tefsir",klasik:"Klasik eserler"};
const E=(t,c,...k)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...k.filter(x=>x!=null));return e};
const spans=(a)=>a.map(s=>s.ref?E("span","ref",String(s.ref)):(()=>{let n=s.ar?E("bdi","ar",s.t):s.code?E("code","",s.t):document.createTextNode(s.t);if(s.i)n=E("em","",n);if(s.b)n=E("strong","",n);return n})());
const places=(l)=>[E("div","bas",l.title),l.summary?E("div","kucuk",l.summary):null,(()=>{const o=E("ol");l.rows.slice(0,10).forEach(r=>o.append(E("li","",r.ref+" ",E("span","kucuk",(r.why||[]).join(" · ")))));return o})(),l.rows.length>10?E("div","kucuk",(l.rows.length-10)+" yer daha"):null];
const draw=(b)=>({
 paragraph:()=>E("p","",...spans(b.spans)), heading:()=>E("h2","",...spans(b.spans)), divider:()=>E("hr"),
 list:()=>{const o=E(b.ordered?"ol":"ul");b.items.forEach(i=>o.append(E("li","",...spans(i.spans))));return o},
 fold:()=>E("div","kutu",E("div","bas",b.title),...b.blocks.map(draw)),
 places:()=>E("div","kutu",E("div","bas",b.title),b.note?E("div","kucuk",b.note):null,...b.lists.flatMap(places)),
 quote:()=>E("div","q"+(b.verified?"":" bad"),E("div","k",(LAYER[b.layer]||"Alıntı")+(b.publisher_translation?" · nâşirin meali":"")+(b.verified?"":" · doğrulanamadı")),E("div",b.script,...spans(b.spans||[{t:b.text}]),...(b.spans||[]).some(s=>s.ref)?[]:b.refs.map(r=>E("span","ref",String(r.n)))),
   b.translation?E("div","tr",E("b","",[b.translation.ref,b.translation.label].filter(Boolean).join(" · ")),...spans(b.translation.spans)):null),
}[b.type]||(()=>E("p","",b.text)))();
window.ciz=(q,a)=>{const s=document.getElementById("ekran");s.append(E("div","soru",q),...a.blocks.map(draw));
 if(a.sources.length){const k=E("div","kaynak",E("h2","","Kaynaklar"));const g=new Map();a.sources.forEach(x=>{if(!g.has(x.header)){g.set(x.header,E("section","",E("h4","",x.header)));k.append(g.get(x.header))}g.get(x.header).append(E("div","",E("i","",String(x.n)),E("span","",(x.label||"Bölümün tamamı")+(x.verified?"":" ⚠"))))});
  k.append(E("p","kucuk","Kaynak: "+[...new Set(a.sources.map(x=>x.source_name).filter(Boolean))].join(", ")));s.append(k)}
 return document.fonts.ready.then(()=>1)};
</script></html>"""

SAYFA = """<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>S30.1: aynı cevap, iki çizim</title><style>
body{{margin:0;font:16px/1.55 system-ui,sans-serif;color:#1d1d18;background:#e9e7df}}
main{{max-width:900px;margin:auto;padding:24px 16px}} section{{margin:0 0 48px}} h1{{font-size:22px}} h2{{font-size:18px;margin:0 0 10px}}
.iki{{display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:start}} figure{{margin:0}}
figcaption{{font-weight:600;font-size:14px;margin:0 0 6px;color:#4b5a2a}}
img{{width:100%;display:block;border:1px solid #cfccc0;border-radius:14px;background:#f9f8f4}}
nav a{{display:block;padding:2px 0;color:#4b5a2a}}</style><main>
<h1>Aynı cevap, iki çizim</h1>
<p>Solda cevabın bugün sitede göründüğü hâl. Sağda aynı kaydın yeni API'den gelen parçalarla çizilmiş hâli. Bakılacak şey
içeriktir: eksik ya da yeri değişmiş bir söz, yanlış numara, yanlış yere bağlanmış bir tercüme var mı? Sağın görünüşü
taslaktır, uygulamanın ekranları S30.5'te çizilecek. Kapalı kutular iki tarafta da açılmıştır.</p>
<nav>{nav}</nav>{body}</main></html>"""


async def run(args) -> None:
    import uvicorn
    from playwright.async_api import async_playwright
    from risale_mcp import sohbet, sohbet_hesap
    rows = json.loads(Path(args.girdi).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        config = sohbet_hesap.Config(prefix="/", site=f"http://127.0.0.1:{PORT}")
        store = sohbet_hesap.Store(Path(tmp) / "s.db")
        store.google_login(WHO)
        convs = sohbet.Conversations(store)
        ids = [convs.add(WHO, None, r["question"], {"raw": "", "markdown": r["markdown"], "sources": r["sources"],
                                                    "lang": r.get("lang") or "tr"})[0] for r in rows]
        token = store.open_session(WHO)
        chat = sohbet.Chat(sohbet._library(), None, config)              # model yok: soru sorulmaz
        app = sohbet.build(chat, store, sohbet_hesap.LogMailer(Path(tmp) / "e.log"), config)
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="warning"))
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        while not server.started:
            time.sleep(0.05)
        base = f"http://127.0.0.1:{PORT}/"
        try:
            async with async_playwright() as pw:
                browser = await pw.chromium.launch(executable_path=BROWSER, args=["--disable-gpu"])
                ctx = await browser.new_context(viewport={"width": 390, "height": 12000}, device_scale_factor=1.5,
                                                bypass_csp=True, color_scheme="light")
                await ctx.add_cookies([{"name": sohbet_hesap.COOKIE, "value": token, "url": base}])
                await ctx.add_init_script("localStorage.setItem('sohbet-tur','1')")
                await ctx.route("**/cizici.html", lambda r: r.fulfill(body=CIZICI, content_type="text/html; charset=utf-8"))

                async def one(i: int) -> tuple[bytes, bytes]:
                    site = await ctx.new_page()
                    await site.goto(f"{base}#k/{ids[i]}")
                    await site.wait_for_selector(".tur .cevap > *")
                    await site.add_style_tag(content=".tur .geri{display:none!important}")
                    await site.evaluate("document.querySelectorAll('.tur details').forEach(d=>d.open=true)")
                    await site.evaluate("document.fonts.ready.then(()=>1)")
                    left = await site.locator(".tur").first.screenshot(type="jpeg", quality=72)
                    got = await ctx.request.get(f"{base}api/v1/conversation?id={ids[i]}",
                                                headers={"Authorization": f"Bearer {token}"})
                    turn = (await got.json())["turns"][0]
                    page = await ctx.new_page()
                    await page.goto(f"{base}cizici.html")
                    await page.evaluate("([q,a])=>ciz(q,a)", [turn["question"], turn["answer"]])
                    right = await page.locator("#ekran").screenshot(type="jpeg", quality=72)
                    await site.close()
                    await page.close()
                    return left, right
                shots = [await one(i) for i in range(len(rows))]     # koşutta uzun sayfaların görüntüsü çift basıldı
                await browser.close()
        finally:
            server.should_exit = True
            thread.join(10)
    img = lambda b, alt: f'<img alt="{alt}" src="data:image/jpeg;base64,{base64.b64encode(b).decode()}">'  # noqa: E731
    body = "".join(f'<section id="c{i}"><h2>{i + 1}. {html.escape(r["question"])}</h2><div class="iki"><figure><figcaption>Site</figcaption>'
                   f'{img(a, "Sitedeki çizim")}</figure><figure><figcaption>Bloklardan</figcaption>{img(b, "Bloklardan çizim")}</figure></div></section>'
                   for i, (r, (a, b)) in enumerate(zip(rows, shots)))
    nav = "".join(f'<a href="#c{i}">{i + 1}. {html.escape(r["question"])}</a>' for i, r in enumerate(rows))
    out = Path(args.cikti)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(SAYFA.format(nav=nav, body=body), encoding="utf-8")
    if args.goruntu:
        for i, (a, b) in enumerate(shots):
            Path(args.goruntu, f"{i}-site.jpg").write_bytes(a)
            Path(args.goruntu, f"{i}-blok.jpg").write_bytes(b)
    print(out, f"{out.stat().st_size / 1e6:.1f} MB, {len(rows)} cevap")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("girdi")
    p.add_argument("--cikti", default=str(ROOT / "data" / "interim" / "sohbet" / "s30-yan-yana.html"))
    p.add_argument("--goruntu", help="görüntüler ayrıca bu klasöre")
    asyncio.run(run(p.parse_args()))
