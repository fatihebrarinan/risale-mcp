"""E7.5'in sonucu, kullanıcının okuması için sade sayfa (B19.6, 2026-12-07; kullanıcının isteği: ilk sayfa ne
istendiğini söylemiyordu).

    uv run python scripts/e7-turkce-okuma.py      # data/d1/masa/e7-turkce-okuma.html ve data/d1/b3/gorev-e7-turkce-okuma.json
    scripts/taslak-gonder.sh data/d1/masa/e7-turkce-okuma.html

Risale'nin hadisi yalnız Türkçe aktardığı 17 söz (iki yapay zekâ okuyucusunun ikisinin de "aynı söz" ya da "bir
kısmı" dediği, `data/library/hadis/turkce-okuma.json` › found): her sözün altında eşleşen rivayetlerin ilgili Arapça
kısmı, onun yapay zekâ tercümesi (oturumun, 2026-12-07; okuyucuların notlarından ve rivayetin kendisinden) ve tek
cümlelik fark notu. Okuyucu her söz için "Aynı söz", "Kısmen", "Değil" ya da "Emin değilim" seçer, isterse not yazar;
kararlar masa sunucusuna (`/api/okuma/<görev>/karar/<yer>`). Arapça kısım okuyucuların notundaki «…» alıntısıdır ve
kelimeleri rivayetin hadis veritabanındaki tam metninde aynı sırayla aranır (Feyz'de araya şerh girer; bulunmazsa
betik durur); tam metin "Rivayetin metni"nde açılır.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from risale_mcp.normalize import search_words

ROOT = Path(__file__).resolve().parents[1]
GOREV = "e7-turkce-okuma"
PAGE = ROOT / "data" / "d1" / "masa" / f"{GOREV}.html"
TASK = ROOT / "data" / "d1" / "b3" / f"gorev-{GOREV}.json"
SOURCE = ROOT / "data" / "library" / "hadis" / "turkce-okuma.json"
RISALE_DB = ROOT / "data" / "dist" / "genel" / "risale.db"
HADIS_DB = ROOT / "data" / "dist" / "hadis" / "hadis.db"

# rivayet → (okuyucuların notundaki Arapça kısım, yapay zekâ tercümesi, fark notu)
PAIRS = {
    "abudawud/3661": ("والله لأن يهدى بهداك رجل واحد خير لك من حمر النعم",
                      "Allah'a yemin olsun ki senin vesilenle bir tek adamın hidayete ermesi, senin için kırmızı "
                      "develerden daha hayırlıdır.",
                      "Rivayet \"kırmızı develer\" diyor, Risale \"kırmızı koyun, keçiler\" diye aktarıyor. Okuyuculara "
                      "göre bu kısımda sözü söyleyen açıkça anılmıyor."),
    "mecma/9714": ("لأن يهدي الله على يديك رجلا من أهل الشرك خير لك من أن يكون لك حمر النعم",
                   "Allah'ın senin elinle müşriklerden bir adamı hidayete erdirmesi, kırmızı develerin senin olmasından "
                   "daha hayırlıdır.",
                   "Rivayette \"müşriklerden bir adam\" kaydı var. Heysemî senette kopukluk olduğunu not ediyor."),
    "ihsan/7230": ("طوبى لمن رآني وآمن بي وطوبى، ثم طوبى لمن آمن بي ولم يرني",
                   "Beni görüp bana iman edene ne mutlu. Beni görmeden bana iman edene ise ne mutlu, yine ne mutlu.",
                   "Risale'deki \"âhirzaman\" kaydı rivayette yok. Görmeden iman edene müjde tekrarlanıyor."),
    "darimi/2786": ("نعم، قوم يكونون من بعدكم يؤمنون بي ولم يروني",
                    "Evet, sizden sonra gelecek bir topluluk: beni görmedikleri hâlde bana iman ederler.",
                    "\"Bizden daha hayırlısı var mı?\" sorusuna verilen cevap. Risale'nin \"daha makbul\" demesi bu "
                    "soruya karşılık geliyor."),
    "ihsan/7232": ("طوبى لمن رآني وآمن بي، وطوبى سبع مرات لمن آمن بي ولم يرني",
                   "Beni görüp bana iman edene ne mutlu. Beni görmeden bana iman edene ise yedi kere ne mutlu.",
                   "\"Âhirzaman\" kaydı rivayette yok."),
    "tirmidhi/2186": ("فإنها تذهب تستأذن في السجود فيؤذن لها",
                      "Güneş gider, secde etmek için izin ister ve ona izin verilir.",
                      "Bu lafızda Arş geçmiyor, secde ve izin geçiyor."),
    "ihsan/6154": ("تذهب حتى تنتهي تحت العرش عند ربها، ثم تستأذن، فيؤذن لها",
                   "Gider, Rabbinin katında Arş'ın altına varır, sonra izin ister ve ona izin verilir.",
                   "Arş ve izin var, secde bu kısımda geçmiyor."),
    "ihsan/6153": ("تجري حتى تنتهي إلى مستقرها تحت العرش، فتخر ساجدة",
                   "Akar, Arş'ın altındaki karar yerine varır ve secdeye kapanır.",
                   "Arş ve secde var, izin istemesi açıkça geçmiyor. Rivayet ayrıca güneşin batıdan doğmasını anlatıyor."),
    "ihsan/6769": ("ويرى الرجل تتبعه أربعون امرأة من قلة الرجال، وكثرة النساء",
                   "Erkeklerin azlığından ve kadınların çokluğundan, bir erkeğin peşinden kırk kadının gittiği görülür.",
                   "Rivayet \"nezaret eder\" değil \"peşinden gider\" diyor. Uzun bir rivayetin bir kısmı."),
    "nasai/2089": ("فلما جاءه صكه ففقأ عينه",
                   "Ölüm meleği ona gelince Mûsâ ona tokat vurdu ve gözünü çıkardı.",
                   "Rivayet \"Azrâil\" değil \"ölüm meleği\" diyor. Kıssanın bu kısmını kimin anlattığı açık değil, "
                   "yalnız sondaki cümle açıkça Peygamber'e nisbet ediliyor."),
    "ihsan/6223": ("أرسل ملك الموت إلى موسى ليقبض روحه فلطمه موسى ففقأ عينه",
                   "Ölüm meleği ruhunu almak için Mûsâ'ya gönderildi. Mûsâ ona tokat vurdu ve gözünü çıkardı.",
                   "Rivayet \"Azrâil\" değil \"ölüm meleği\" diyor. Uzun bir rivayetin bir kısmı."),
    "feyz/8262": ("منا الذي يصلي عيسى ابن مريم خلفه",
                  "Meryem oğlu İsâ'nın arkasında namaz kılacağı kişi bizdendir.",
                  "Mehdî adı rivayetin kendisinde değil, Münâvî'nin şerhinde geçiyor. Şerh senette zayıflık olduğunu "
                  "söylüyor."),
    "darimi/2874": ("إنه ليرى مخ ساقهما من وراء سبعين حلة",
                    "Yetmiş elbisenin ardından o iki eşin bacak kemiklerinin iliği görünür.",
                    "Rivayet \"hûriler\" değil, Cennet ehlinden herkesin \"iki eşi\" diyor."),
    "ihsan/7397": ("وإنه يكون عليها سبعون ثوبا، فينفذها بصره حتى يرى مخ ساقها من وراء ذلك",
                   "Üzerinde yetmiş elbise olur, kocasının bakışı onları geçer, öyle ki onların ardından bacağının "
                   "iliğini görür.",
                   "Uzun bir rivayetin bir kısmı."),
    "delail/s02238": ("من تقول علي ما لم أقل فليتبوأ مقعده من النار",
                      "Benim söylemediğim bir sözü bana mal eden, ateşteki yerine hazırlansın.",
                      "\"Bilerek\" kaydı bu lafızda yok."),
    "ihsan/1052": ("من كذب علي متعمدا فليتبوأ بيتا من جهنم",
                   "Bilerek bana yalan isnat eden, Cehennem'de bir evine hazırlansın.",
                   "\"Yer\" yerine \"ev\" diyor, öbür kısımlar Risale'nin aktarımıyla aynı."),
    "ihsan/31": ("من كذب علي متعمدا، فليتبوأ مقعده من النار",
                 "Bilerek bana yalan isnat eden, ateşteki yerine hazırlansın.",
                 "Risale'nin aktarımıyla aynı."),
    "tirmidhi/3788": ("إني تارك فيكم ما إن تمسكتم به لن تضلوا بعدي",
                      "Size, sımsıkı tutunursanız benden sonra asla sapmayacağınız şeyi bırakıyorum: Allah'ın Kitabı "
                      "ve soyum, Ehl-i Beytim.",
                      "Risale \"necat bulursunuz\" diyor, rivayet \"sapmazsınız\" diyor."),
    "mustedrek/4711": ("إني تارك فيكم الثقلين كتاب الله وأهل بيتي",
                       "Size iki ağır emanet bırakıyorum: Allah'ın Kitabı ve Ehl-i Beytim.",
                       "\"Tutunursanız kurtulursunuz\" kısmı bu lafızda yok."),
    "feyz/2631": ("إني تارك فيكم خليفتين كتاب الله",
                  "Size iki halef bırakıyorum: Allah'ın Kitabı ve soyum, Ehl-i Beytim.",
                  "Tutunma kaydı rivayette değil, Münâvî'nin şerhinde geçiyor."),
    "musned/6895": ("إن العبد إذا كان على طريقة حسنة من العبادة ثم مرض قيل للملك الموكل به اكتب له مثل عمله إذا كان طليقا",
                    "Kul ibadette güzel bir yol üzere iken hastalanırsa, ona görevli meleğe \"Sağlığında yaptığı "
                    "amelin benzerini ona yaz\" denir.",
                    "Anlam aynı."),
    "abudawud/3091": ("إذا كان العبد يعمل عملا صالحا فشغله عنه مرض أو سفر كتب له كصالح ما كان يعمل وهو صحيح مقيم",
                      "Kul salih bir amel işlerken hastalık ya da yolculuk onu bundan alıkoyarsa, sağlıklı ve yerinde "
                      "iken yaptığı salih amel gibi ona yazılır.",
                      "Rivayet yolculuğu da sayıyor, Risale yalnız hastalığı anıyor."),
    "ihsan/2929": ("إذا سافر ابن آدم أو مرض، كتب الله له من الأجر مثل ما كان يعمل وهو مقيم صحيح",
                   "Âdemoğlu yolculuğa çıkar ya da hastalanırsa, Allah ona yerinde ve sağlıklı iken yaptığının sevabı "
                   "kadar yazar.",
                   "Rivayet yolculuğu da sayıyor, Risale yalnız hastalığı anıyor."),
    "mecma/14104": ("فنبع الماء مثل عصا موسى من أصابع رسول الله",
                    "Su, Resûlullah'ın parmaklarından Mûsâ'nın asası gibi fışkırdı.",
                    "İbn Abbâs anlatıyor, \"ben gördüm\" ifadesi yok."),
    "bukhari/167": ("فرأيت الماء ينبع من تحت أصابعه حتى توضؤوا من عند آخرهم",
                    "Suyun parmaklarının altından kaynadığını gördüm, öyle ki hepsi, sonuncusuna kadar abdest aldılar.",
                    "Anlatan sahâbî \"gördüm\" diyor."),
    "ihsan/6546": ("فجعلت أنظر الماء ينبع من بين أصابعه",
                   "Suyun parmaklarının arasından kaynamasına bakakaldım.",
                   "Enes anlatıyor."),
    "musned/15468": ("يقتل ابن مريم المسيح الدجال بباب لد",
                     "Meryem oğlu, Mesih Deccâl'i Lüd kapısında öldürür.",
                     "Rivayet yeri de veriyor (Lüd kapısı), Risale vermiyor."),
    "mecma/3936": ("إن أرواح المؤمنين في أجواف طير خضر تعلق في شجر الجنة",
                   "Müminlerin ruhları yeşil kuşların içindedir, Cennet'in ağaçlarından yerler.",
                   "Ümmü Mübeşşir naklediyor. Heysemî bir râvinin tedlis yaptığını not ediyor."),
    "feyz/4278": ("الدنيا سبعة آلاف سنة أنا في آخرها ألفا",
                  "Dünya yedi bin yıldır, ben onun son bin yılındayım.",
                  "Münâvî bu haberi \"ma'lûl\" (kusurlu) diye niteliyor."),
    "mecma/3759": ("عودوا المرضى ومروهم فليدعوا لكم فإن دعوة المريض مستجابة",
                   "Hastaları ziyaret edin ve size dua etmelerini isteyin, çünkü hastanın duası kabul olunur.",
                   "Heysemî bir râvinin metrûk olduğunu not ediyor."),
    "feyz/595": ("إذا دخلت على مريض فمره يدعو لك فإن دعاءه كدعاء الملائكة",
                 "Bir hastanın yanına girdiğinde sana dua etmesini iste, çünkü onun duası meleklerin duası gibidir.",
                 "\"Kabul olunur\" yerine \"meleklerin duası gibidir\" diyor."),
    "kenz/35334": ("فجرت أربعة أنهار من الجنة الفرات والنيل وسيحان وجيحان",
                   "Cennet'ten dört nehir fışkırdı: Fırat, Nil, Seyhan ve Ceyhan.",
                   "Rivayet nehirlerin adlarını veriyor. Bu kısımda sözü söyleyen açıkça anılmıyor."),
    "musned/7544": ("فجرت أربعة أنهار من الجنة الفرات والنيل وسيحان وجيحان",
                    "Cennet'ten dört nehir fışkırdı: Fırat, Nil, Seyhan ve Ceyhan.",
                    "Rivayet nehirlerin adlarını veriyor."),
}
SPEAKER = {"prophet": "Peygamber'in sözü olarak", "other": "Sahâbînin anlatımı",
           "unclear": "Söyleyen bu kısımda açıkça anılmıyor"}


def _in_order(part: str, full: str) -> bool:
    """Parçanın kelimeleri tam metinde aynı sırayla geçiyor mu (Feyzü'l-Kadîr'de hadisin sözleri şerhin arasında)."""
    it = iter(search_words(full))
    return all(w in it for w in search_words(part))


def main() -> None:
    src = json.loads(SOURCE.read_text(encoding="utf-8"))
    db = sqlite3.connect(f"file:{RISALE_DB}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    hdb = sqlite3.connect(f"file:{HADIS_DB}?mode=ro", uri=True)
    items, missing = [], []
    for n, f in enumerate(src["found"], 1):
        row = db.execute("SELECT ref FROM sentences WHERE id = ?", (f["sentence"],)).fetchone()
        if not row:
            raise SystemExit(f"cümle veritabanında yok: {f['sentence']}")
        reports = []
        for r in f["reports"]:
            ar, tr, fark = PAIRS[r["id"]]
            rep = src["reports"][r["id"]]
            got = hdb.execute("SELECT text FROM lib_units WHERE id = ?", (r["id"],)).fetchone()
            full = got[0] if got else ""
            if not _in_order(ar, full):
                missing.append(r["id"])
            num = str(rep["number"])
            reports.append({"id": r["id"], "kitap": rep["book"],
                            "no": f"sıra {int(num[1:])}" if num.startswith("s") else f"no. {num}",
                            "kim": SPEAKER.get(r["speaker"], ""), "ar": ar, "tr": tr, "fark": fark, "tam": full})
        ids = [r["id"] for r in reports]
        same = next((k for k, it in enumerate(items, 1) if [r["id"] for r in it["rivayetler"]] == ids), None)
        items.append({"yer": f"s{n:02d}", "id": f["sentence"], "risale": f["quote"],
                      "yerde": row["ref"].rsplit(" › ", 1)[0], "rivayetler": reports, "ayni": same})
    if missing:
        raise SystemExit(f"Arapça kısım rivayetin parçasında yok: {missing}")
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text(HTML.replace("__DATA__", json.dumps({"gorev": GOREV, "items": items}, ensure_ascii=False)),
                    encoding="utf-8")
    TASK.parent.mkdir(parents=True, exist_ok=True)
    TASK.write_text(json.dumps({
        "id": GOREV, "tur": "tek", "baslik": "Risale'nin yalnız Türkçe aktardığı 17 hadis: eşleşmeler doğru mu?",
        "aciklama": "Risale'nin Arapçasını vermeden Türkçe aktardığı 17 söz ve hadis kitaplarında bulunan karşılıkları. "
                    "Her söz için: Risale'deki söz bu rivayetin aktarımı mı?",
        "sayfa": f"/{GOREV}.html",
        "veri": {"yerler": [{"ad": i["yer"], "baslik": i["id"]} for i in items], "dakika": 30}, "kaynak": "E7.5"},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(PAGE, len(items), "söz,", sum(len(i["rivayetler"]) for i in items), "rivayet")


HTML = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Risale'nin Türkçe aktardığı hadisler</title>
<style>
body{font:17px/1.6 system-ui,sans-serif;max-width:860px;margin:0 auto;padding:1rem;background:#fafaf7;color:#222}
h1{font-size:1.35rem}.muted{color:#666;font-size:.92rem}
.lead{background:#fff;border:1px solid #ddd;border-radius:8px;padding:.8rem 1.1rem}.lead p{margin:.5rem 0}
.item{background:#fff;border:1px solid #ddd;border-radius:8px;padding:1rem 1.1rem;margin:1.2rem 0}.item.done{border-color:#2b6a53}
.risale{font-size:1.12rem;border-left:4px solid #2b6a53;padding:.2rem .8rem;margin:.4rem 0 .8rem}
.riv{border-top:1px solid #eee;padding:.7rem 0 .2rem}.riv .kitap{font-weight:600}
.ar{direction:rtl;font:22px/1.9 "Amiri","Scheherazade New","Noto Naskh Arabic",serif;margin:.3rem 0}
.tr{margin:.1rem 0 .3rem}.tr i{color:#666;font-style:normal;font-size:.85rem}
.fark{background:#fdf6e3;border-radius:4px;padding:.25rem .5rem;font-size:.95rem}
details{margin:.3rem 0;font-size:.9rem}summary{cursor:pointer;color:#2b6a53}
.btns{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.8rem}
.btns button{padding:.45rem .9rem;border:1px solid #aaa;border-radius:6px;background:#f3f3f3;cursor:pointer;font:inherit}
.btns button.on{background:#2b6a53;color:#fff;border-color:#2b6a53}
textarea{width:100%;box-sizing:border-box;margin-top:.5rem;min-height:2.4rem;font:inherit}
.bar{position:sticky;top:0;background:#fafaf7;padding:.5rem 0;border-bottom:1px solid #ddd;display:flex;gap:1rem;align-items:center;flex-wrap:wrap;z-index:1}
</style></head><body>
<h1>Risale'nin yalnız Türkçe aktardığı hadisler: eşleşmeler doğru mu?</h1>
<div class="lead">
<p><b>Ne yapıldı?</b> Risale-i Nur bazı hadisleri Arapçasını vermeden yalnız Türkçe aktarır. Bunların kütüphanedeki
hadis kitaplarında karşılığını aramak için iki yapay zekâ okuyucusu, birbirini görmeden, her Türkçe sözü en yakın
rivayetlerle karşılaştırdı. İkisinin de "aynı söz" ya da "bir kısmı" dediği <b>17 söz</b> aşağıdadır.</p>
<p><b>Sizden istenen:</b> Her sözde, Risale'deki Türkçe söz ile altındaki rivayet(ler)i karşılaştırıp bir seçim
yapmanız. <b>Aynı söz</b>: Risale bu hadisi aktarıyor. <b>Kısmen</b>: hadisin bir kısmını ya da farkla aktarıyor.
<b>Değil</b>: eşleşme yanlış. Rivayetlerden biri yetiyorsa "Aynı söz" seçin, notta hangisi olduğunu yazabilirsiniz.</p>
<p><b>Ne olacak?</b> Bu eşleşmeler bugün yalnız yerelde duruyor, yayındaki araçlarda yok. Sizin okumanız, bunların
"okumayla bulundu" diye bir hadisçiye götürülüp götürülmeyeceğini belirler. Bu bir hüküm değildir: rivayetin sağlamlığı
burada sorulmuyor.</p>
<p class="muted">Arapçanın altındaki Türkçe yapay zekâ tercümesidir (yayımlanmış bir meal değil). Sarı kutudaki not
Risale'nin aktarımıyla rivayet arasındaki farkı söyler. "Rivayetin metni" rivayetin kitaptaki tam metnini açar.</p>
</div>
<div class="bar"><span id="say"></span><button id="bitir" hidden disabled>Okumayı bitir</button><span id="msg" class="muted"></span></div>
<div id="list"></div>
<script>
const D=__DATA__, DATA=D.items, GOREV=D.gorev, API="/api/", KEY="e7-turkce-sade-v1";
let st=JSON.parse(localStorage.getItem(KEY)||"{}"), SERVER=false, DONE=false;
const OPTS=[["ayni","Aynı söz"],["kismen","Kısmen"],["degil","Değil"],["emin_degilim","Emin değilim"]];
function esc(s){const e=document.createElement("span");e.textContent=s;return e.innerHTML}
function msg(t){const m=document.getElementById("msg");m.textContent=t;setTimeout(()=>m.textContent="",4000)}
function save(d){localStorage.setItem(KEY,JSON.stringify(st));count();
 if(SERVER&&!DONE)fetch(`${API}okuma/${GOREV}/karar/${d.yer}`,{method:"PUT",credentials:"same-origin",
  headers:{"Content-Type":"application/json"},body:JSON.stringify({kimlik:d.id,secim:(st[d.yer]||{}).v||null,not:(st[d.yer]||{}).n||""})})
  .then(r=>{if(!r.ok)msg("Sunucuya kaydedilemedi, tarayıcıda duruyor.")}).catch(()=>msg("Sunucuya kaydedilemedi, tarayıcıda duruyor."))}
function count(){const k=DATA.filter(d=>st[d.yer]&&st[d.yer].v).length;
 document.getElementById("say").textContent=`${DATA.length} sözden ${k} tanesi değerlendirildi`+(SERVER?(DONE?" · bitti":" · kaydediliyor"):"");
 const b=document.getElementById("bitir");b.hidden=!SERVER||DONE;b.disabled=k<DATA.length}
function riv(r){return `<div class="riv"><div><span class="kitap">${esc(r.kitap)}</span>, ${esc(r.no)}<span class="muted"> · ${esc(r.kim)}</span></div>
 <div class="ar">${esc(r.ar)}</div>
 <div class="tr"><i>Yapay zekâ tercümesi:</i> ${esc(r.tr)}</div>
 <div class="fark">${esc(r.fark)}</div>
 <details><summary>Rivayetin metni</summary><div class="ar">${esc(r.tam)}</div></details></div>`}
function render(){const L=document.getElementById("list");L.innerHTML="";
 DATA.forEach((d,i)=>{const s=st[d.yer]||{};const box=document.createElement("div");box.className="item"+(s.v?" done":"");
  box.innerHTML=`<div class="muted"><b>${i+1}.</b> ${esc(d.yerde)}</div>
  <div class="risale">${esc(d.risale)}</div>
  <div class="muted">${d.ayni?`Aynı hadisin Risale'deki başka bir yeri: rivayetler ${d.ayni}. sözdekilerle aynı. `:""}Hadis kitaplarında bulunan karşılığı:</div>${d.rivayetler.map(riv).join("")}
  <div class="btns">${OPTS.map(([v,t])=>`<button data-v="${v}" class="${s.v===v?"on":""}"${DONE?" disabled":""}>${t}</button>`).join("")}</div>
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
