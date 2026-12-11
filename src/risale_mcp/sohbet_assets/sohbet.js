// S12.3: sohbet sayfası. Cevap Server-Sent Events ile akar.
// S12.11: kaynaklara ya da alıntıya dokununca metin Kaynaklar panelinde bağlamıyla açılır, cevap yanında kalır.
// S13.1: solda konuşmalar (geçmiş, "Yeni konuşma", en altta ayarlar), sağda Kaynaklar; ikisi de açılıp kapanır, dar
// ekranda çekmecedir. Konuşmalar hesapta saklanır (ayar açıksa; sunucu geçmişi kendisi okur). Ayar kapalıyken konuşma
// S12'deki gibi yalnız bu tarayıcıda (localStorage) durur ve her soruda önceki sorular ve cevaplar yeniden gönderilir.
// Açık konuşmanın kimliği adreste (#k/<kimlik>): sayfa yenilenince ve geri tuşunda aynı konuşma açılır.
// S13.2: panellerin genişliği aradaki çizgiyi sürükleyerek (ya da odaklanıp ok tuşlarıyla) ayarlanır; ayarlar
// sekmelidir (Hesap, Konuşmalar, Kütüphaneler, Görünüm, Belgeler); görünüm (tema, cevapların yazı boyutu) ve genişlikler bu cihazda.
// S13.3: yeni konuşmada örnek sorular sayfanın yeteneklerinden seçilir; cevap beklenirken yapılan adımlar ("… okunuyor")
// dizilir, cevabın üstünde açılır bir özet olarak kalır.
// S13.23.3: kip açılır menüde; öbür kütüphaneler Ayarlar › Kütüphaneler'de seçilir, soru kutusunun üstünde açık
// olanlar küçük bir işaretle görünür (kipin ve konuşmanın açtıkları yalnız o konuşmada).
"use strict";

const P = document.body.dataset.prefix;
const KEY = "sohbet:konusma";          // geçici konuşma (saklama kapalıyken)
const PANELS = "sohbet:paneller";      // geniş ekranda panellerin açık/kapalı tercihi
const WIDTHS = "sohbet:genislik";      // geniş ekranda panellerin genişliği
const LOOK = "sohbet:gorunum";         // tema ve yazı boyutu
const $ = (id) => document.getElementById(id);
const els = { list: $("konusma"), empty: $("bos"), form: $("soru-formu"), input: $("soru"), send: $("gonder"),
  fresh: $("yeni"), side: $("yan"), sideList: $("yan-liste"), sideText: $("yan-metin"), sideTitle: $("yan-baslik"),
  back: $("yan-geri"), close: $("yan-kapat"), open: $("yan-ac"), count: $("yan-sayi"), shade: $("perde"),
  dpath: $("metin-yol"), dsource: $("metin-kaynak"), dbody: $("metin-govde"), dtools: $("metin-araclar"),
  left: $("sol"), leftOpen: $("sol-ac"), leftClose: $("sol-kapat"), history: $("gecmis"), title: $("baslik"),
  quota: $("hak"), settings: $("ayarlar"), settingsOpen: $("ayarlar-ac"), settingsClose: $("ayarlar-kapat"),
  keep: $("sakla"), wipe: $("hepsini-sil"), wipeAsk: $("hepsini-sil-onay"), wipeYes: $("hepsini-sil-evet"),
  wipeNo: $("hepsini-sil-vazgec"), settingsError: $("ayar-hata") };
const SIDE_EMPTY = els.sideList.innerHTML;
const docked = { left: window.matchMedia("(min-width: 960px)"), right: window.matchMedia("(min-width: 1200px)") };
// Dokunmatik ekranda soru kutusuna kendiliğinden odaklanılmaz: klavye açılıp sayfayı kapatıyordu (cevap bitince,
// yeni konuşmada). Okuyucunun kendi seçimiyle (mod seçmek) odaklanma sürer.
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
function focusInput() { if (finePointer.matches) els.input.focus(); }

// S15.3: `base` okuyucunun kalıcı seçimi (Otomatik ya da "Risale-i Nur'dan"), `mode` bu sorunun kipi: öbür kipler
// tek soru sürer, sonra `base`'e dönülür (kullanıcının kararı, 2026-11-30)
const state = { keep: true, questions: null, remaining: null, conversations: [], mode: "otomatik", base: "otomatik",
  models: [], model: null };
// S17.2: hesapsız okuyucu: konuşma yalnız tarayıcıda, rehber tarayıcıda, ayarlarda hesap yerine kayıt ve giriş
const GUEST = document.body.dataset.misafir === "1";
const GUEST_TOUR = "sohbet:rehber-goruldu";
// S13.19.1: paylaşılan sayfa (`/p/<kimlik>`): konuşmanın donmuş kopyası sayfaya gömülü gelir, sayfa salt okunurdur
const SHARED = (() => { const n = $("paylasim-veri"); if (!n) return null; try { return JSON.parse(n.textContent); } catch { return null; } })();
// S13.12: kipler (sunucunun kip kaydından; okuyucu açıkça seçer)
const KIPLER = (() => { try { return JSON.parse($("kipler").dataset.kipler); } catch { return []; } })();
const kipTitle = (id) => (KIPLER.find((k) => k.id === id) || {}).title || "";
// S13.17: öbür kütüphaneler (tefsir, hadis, klasik): okuyucu açar, seçim tarayıcıda kalır; Risale-i Nur hep açık
const KUTUPHANELER = (() => { try { return JSON.parse($("kutuphaneler").dataset.kutuphaneler); } catch { return []; } })();
// S14.4 (kullanıcının kararı, 2026-11-28): genel sayfada (Kur'ân ve Sünnet merkezli) bütün kütüphaneler varsayılan
// açıktır, okuyucu kapatabilir; seçim ayrı anahtarda (eski sayfadaki "yalnız Risale" seçimi taşınmasın). "Risale-i
// Nur'dan" kipi bugünkü sayfadır: yalnız Risale; seçildiyse hatırlanır.
const GENEL = document.body.dataset.genel === "1";
const LIB_KEY = GENEL ? "sohbet:kutuphaneler:genel" : "sohbet:kutuphaneler";
const MODE_KEY = "sohbet:mod";
const RISALE_ONLY = "risale";
const libTitle = (id) => (KUTUPHANELER.find((k) => k.id === id) || {}).title || id;
// S16.2 (kullanıcının kararı, 2026-11-29): dar yerde kısa adlar (soru etiketi, seçici satırı)
const SHORT = { tefsir: "Tefsir", hadis: "Hadis", klasik: "Klasik" };
const libShort = (id) => SHORT[id] || libTitle(id);
const DEFAULT_LIBS = () => (GENEL ? KUTUPHANELER.map((k) => k.id) : []);
const sameSet = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
// Varsayılandan farklı seçimin kısa adı ("Risale · Hadis"); varsayılansa boş. B15.6: Risale kapalıysa adı yok
function libraryTag(ids, mode, risaleOff = false) {
  if (kipOf(mode).risale_only || (!risaleOff && sameSet([...ids], DEFAULT_LIBS()))) return "";
  return [...(risaleOff ? [] : ["Risale"]), ...KUTUPHANELER.filter((k) => ids.includes(k.id)).map((k) => libShort(k.id))].join(" · ");
}
// B15.6 (kullanıcının onayı, 2026-12-02): genel sayfada okuyucu Risale-i Nur'u da kapatabilir (Kur'ân her zaman
// açık); B15.7: klasik eserlerin ilim grupları tek tek kapanır. İkisi de tarayıcıda kalır.
const RISALE_OFF_KEY = "sohbet:risale-kapali", GROUPS_KEY = "sohbet:klasik-kapali";
state.risaleOff = GENEL && (() => { try { return localStorage.getItem(RISALE_OFF_KEY) === "1"; } catch { return false; } })();
state.closedGroups = (() => { try { return JSON.parse(localStorage.getItem(GROUPS_KEY) || "[]") || []; } catch { return []; } })();
const saveClosed = () => {
  try {
    if (state.risaleOff) localStorage.setItem(RISALE_OFF_KEY, "1"); else localStorage.removeItem(RISALE_OFF_KEY);
    localStorage.setItem(GROUPS_KEY, JSON.stringify(state.closedGroups));
  } catch { /* yalnız bu sayfada */ }
};
// Bu soruda Risale kapalı mı: "Risale-i Nur'dan" kipi ve kalıcı seçimi açar, öbür kütüphane açık değilse açık sayılır
function risaleClosed(mode = state.mode) {
  return state.risaleOff && !kipOf(mode).risale_only && state.base !== RISALE_ONLY && activeLibraries(mode).length > 0;
}
state.libraries = (() => {
  try { const raw = localStorage.getItem(LIB_KEY);
    const v = raw === null ? (GENEL ? KUTUPHANELER.map((k) => k.id) : []) : JSON.parse(raw) || [];
    return v.filter((id) => KUTUPHANELER.some((k) => k.id === id)); } catch { return GENEL ? KUTUPHANELER.map((k) => k.id) : []; }
})();
if (GENEL) { try { if (localStorage.getItem(MODE_KEY) === RISALE_ONLY) state.mode = state.base = RISALE_ONLY; } catch { /* yok */ } }

const kipOf = (id) => KIPLER.find((k) => k.id === id) || {};
const saveLibraries = () => { try { localStorage.setItem(LIB_KEY, JSON.stringify(state.libraries)); } catch { /* yalnız bu sayfada */ } };

// S13.23.3: bu soruda açık olacak kütüphaneler: okuyucunun seçimi, kipin açtıkları ve konuşmada kullanılanlar
// (sunucu da aynısını yapar: `Chat.ask`); işaret yalnız gösterir, seçim Ayarlar › Kütüphaneler'dedir
function activeLibraries(mode = state.mode) {
  if (kipOf(mode).risale_only) return [];       // S14.4: yalnız Risale (sunucu da öyle yapar)
  if (state.base === RISALE_ONLY && mode !== RISALE_ONLY) {    // S15.3: kip yalnız kendi kütüphanesiyle
    if (mode === "tarama") return [];
    return KUTUPHANELER.filter((k) => (kipOf(mode).libraries || []).includes(k.id)).map((k) => k.id);
  }
  const on = new Set(state.libraries);
  for (const id of kipOf(mode).libraries || []) on.add(id);
  for (const t of (cur && cur.turns) || []) for (const id of t.libraries || []) on.add(id);
  return KUTUPHANELER.filter((k) => on.has(k.id)).map((k) => k.id);
}

function renderLibraries() {
  const b = $("kutuphaneler");
  b.hidden = !KUTUPHANELER.length;
  if (b.hidden) return;
  const ids = activeLibraries();
  const off = risaleClosed();
  // S16.2: hepsi açıksa tek söz, değilse kısa adlar (telefonda tek satır); B15.6: Risale kapalıysa adı yok
  $("kutuphane-ad").textContent = !ids.length ? "Risale-i Nur"
    : !off && sameSet(ids, KUTUPHANELER.map((k) => k.id)) && !state.closedGroups.length ? "Bütün kütüphaneler"
    : [...(off ? [] : ["Risale"]), ...ids.map(libShort)].join(" · ");
  b.setAttribute("aria-label", "Kütüphaneler: " + [...(off ? [] : ["Risale-i Nur"]), ...ids.map(libTitle)].join(", ")
    + ". Değiştirmek için Ayarlar'ı açar.");
}

function renderLibraryChoices() {
  const box = $("kutuphane-secimleri");
  box.innerHTML = "";
  const row = (title, hint, checked, disabled, onChange) => {
    const label = el("label", "secenek kutuphane-secim");
    const input = document.createElement("input");
    input.type = "checkbox"; input.checked = checked; input.disabled = disabled;
    if (onChange) input.addEventListener("change", () => onChange(input.checked));
    const text = el("span", "", `<strong>${esc(title)}</strong><span class="small">${esc(hint)}</span>`);
    label.append(input, text);
    box.append(label);
  };
  if (GENEL) $("kutuphane-giris").textContent = "Cevaplar açık kütüphanelerden gelir: önce Kur'ân ve hadis, sonra "
    + "açıklayanlar. Yalnız Risale-i Nur'dan cevap için soru kutusunun üstündeki menüden “Risale-i Nur'dan” modunu seçin.";
  const lastOne = () => state.risaleOff ? state.libraries.length <= 1 : false;     // en az bir kütüphane açık kalır
  if (GENEL) {
    row("Risale-i Nur", "Bediüzzaman Said Nursî'nin eserleri. Kapatırsanız cevaplar öbür kütüphanelerden gelir, Kur'ân her zaman açıktır.",
      !state.risaleOff, !state.risaleOff && !state.libraries.length, (on) => {
        state.risaleOff = !on;
        saveClosed(); renderLibraryChoices(); renderLibraries();
      });
  } else row("Risale-i Nur", "Bediüzzaman Said Nursî'nin eserleri, her soruda açık.", true, true);
  for (const k of KUTUPHANELER) {
    const on0 = state.libraries.includes(k.id);
    row(k.title, k.hint, on0, on0 && lastOne(), (on) => {
      state.libraries = on ? [...new Set([...state.libraries, k.id])] : state.libraries.filter((x) => x !== k.id);
      saveLibraries(); renderLibraryChoices(); renderLibraries();
    });
    if (k.groups && k.groups.length) {                  // B15.7: klasik eserlerin ilim grupları
      const sub = el("div", "kutuphane-gruplar");
      for (const g of k.groups) {
        const label = el("label", "secenek kutuphane-secim grup");
        const input = document.createElement("input");
        input.type = "checkbox"; input.checked = on0 && !state.closedGroups.includes(g.id); input.disabled = !on0;
        input.addEventListener("change", () => {
          state.closedGroups = input.checked ? state.closedGroups.filter((x) => x !== g.id) : [...new Set([...state.closedGroups, g.id])];
          if (k.groups.every((x) => state.closedGroups.includes(x.id))) {     // hepsi kapandı: klasik kapanır
            if (lastOne()) { state.closedGroups = state.closedGroups.filter((x) => x !== g.id); }
            else { state.libraries = state.libraries.filter((x) => x !== k.id); state.closedGroups = []; saveLibraries(); }
          }
          saveClosed(); renderLibraryChoices(); renderLibraries();
        });
        label.append(input, el("span", "", `<strong>${esc(g.title)}</strong><span class="small">${esc(g.hint)}</span>`));
        sub.append(label);
      }
      box.append(sub);
    }
  }
  if (GENEL && state.risaleOff) box.append(el("p", "small kutuphane-not", "Risale-i Nur kapalı: “Risale-i Nur'dan” modu onu yine açar. En az bir kütüphane açık kalır."));
}

// S13.23.3: kip açılır menüde (kipler çoğalınca düğmeler sığmaz); her kipin altında kısa açıklaması
const kipButton = $("kip-dugme"), kipList = $("kip-liste");
function renderModes() {
  const box = $("kipler");
  box.hidden = KIPLER.length < 2;
  const k = kipOf(state.mode);
  $("kip-ad").textContent = k.title || "";
  kipButton.classList.toggle("ozel", state.mode !== "otomatik");
  els.input.placeholder = k.id && k.id !== "serbest" && k.id !== "otomatik" ? k.hint + "…" : "Sorunuzu yazın…";
  kipList.innerHTML = "";
  for (const x of KIPLER.filter((m) => !m.hidden)) {      // S15.3: serbest soru menüde yok, Otomatik'in içinde
    const li = el("li", "kip-secenek", `<strong>${esc(x.title)}</strong><span>${esc(x.hint)}</span>`);
    li.id = "kip-" + x.id;
    li.dataset.id = x.id;
    li.setAttribute("role", "option");
    li.setAttribute("aria-selected", String(x.id === state.mode));
    li.addEventListener("click", () => chooseMode(x.id));
    kipList.append(li);
  }
  renderLibraries();
}
function chooseMode(id) {
  state.mode = id;
  if (id === "otomatik" || id === RISALE_ONLY) {      // S15.3: kalıcı seçimler; öbürleri tek soru
    state.base = id;
    if (GENEL) { try { localStorage.setItem(MODE_KEY, id === RISALE_ONLY ? RISALE_ONLY : ""); } catch { /* yok */ } }
    if (GENEL && !cur.turns.length) renderExamples();      // S22: örnekler kalıcı seçime göre (Risale listesi)
  }
  closeModes();
  renderModes();
  els.input.focus();
}
let kipActive = 0;
function markActive(i) {
  const items = [...kipList.children];
  kipActive = (i + items.length) % items.length;
  items.forEach((li, j) => li.classList.toggle("etkin", j === kipActive));
  kipList.setAttribute("aria-activedescendant", items[kipActive].id);
  items[kipActive].scrollIntoView({ block: "nearest" });
}
function openModes() {
  kipList.hidden = false;
  kipButton.setAttribute("aria-expanded", "true");
  markActive(Math.max(0, KIPLER.filter((m) => !m.hidden).findIndex((k) => k.id === state.mode)));
  kipList.focus();
}
function closeModes(focusButton = false) {
  if (kipList.hidden) return;
  kipList.hidden = true;
  kipButton.setAttribute("aria-expanded", "false");
  if (focusButton) kipButton.focus();
}
kipButton.addEventListener("click", () => (kipList.hidden ? openModes() : closeModes()));
kipButton.addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowUp" || ev.key === "ArrowDown") { ev.preventDefault(); openModes(); }
});
kipList.addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowDown") { ev.preventDefault(); markActive(kipActive + 1); }
  else if (ev.key === "ArrowUp") { ev.preventDefault(); markActive(kipActive - 1); }
  else if (ev.key === "Home") { ev.preventDefault(); markActive(0); }
  else if (ev.key === "End") { ev.preventDefault(); markActive(-1); }
  else if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); chooseMode(KIPLER.filter((m) => !m.hidden)[kipActive].id); }
  else if (ev.key === "Escape" || ev.key === "Tab") { ev.preventDefault(); closeModes(true); }
});
document.addEventListener("click", (ev) => { if (!$("kipler").contains(ev.target)) closeModes(); });
$("kutuphaneler").addEventListener("click", () => openSettings("sekme-kutuphaneler"));
let cur = { id: null, title: "", turns: [] };    // açık konuşma; turda q, markdown, sources, corrected, feedback, n, a
let busy = false;

function loadLocal() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
}
function saveLocal() {
  if (cur.id) return;                  // saklanan konuşma sunucuda
  try { localStorage.setItem(KEY, JSON.stringify(cur.turns)); } catch { /* dolu ya da kapalı: konuşma yalnız sayfada */ }
}

// S26 (1): kişisiz olay sayacı (`sayac.EVENTS`): yalnız olayın adı gider, sunucu gün başına sayar
function track(name) {
  try { navigator.sendBeacon(`${P}olay`, name); } catch { /* sayılmazsa bir şey olmaz */ }
}

async function api(path, body) {
  const r = await fetch(`${P}api/${path}`, body === undefined ? { credentials: "same-origin" } : {
    method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body) });
  if (r.status === 401) { location.href = `${P}giris?next=${encodeURIComponent(P)}`; throw new Error("Oturum kapandı."); }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || "İstek yerine getirilemedi.");
  return data;
}

// ------------------------------------------------------------ Markdown (küçük, yalnız cevabın kullandıkları)

function esc(s) {
  return s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// B9: eski cevapların âyet blokları risaleoku'nun (Diyanet'in Hamdullah yazı tipinin) kodlamasıyla saklandı; bugün
// `kuran_turk.display` Diyanet'in standart Unicode'una çevirir. Blok yalnız eski kodlamaya özgü bir karakter taşıyorsa
// aynı çeviri burada yapılır (yeni metinde bunların hiçbiri yok, tests/test_kuran_turk.py denetler).
const HAMDULLAH = {"\u06EA": "\u0656", "\u06DC": "\u0615", "\u06D8": "\u0617", "\u06D6": "\u08D5", "\u06D7": "\u08D7",
  "\u06E0": "\u08DE", "\u06E2": "\u06D8", "\u06DF": "\u08D6", "\u06EC": "\u{10EFE}", "\u06EB": "\u{10EFF}", "\u06E8": "\u08D9",
  "\u06D4": "\u{10EFD}", "\u069A": "\u06E9", "\u202A": "", "\u202C": ""};
const HAMDULLAH_ONLY = /[\u06EA\u06DC\u06D6\u06D7\u06E0\u06E2\u06DF\u06EC\u06EB\u06E8\u06D4\u069A]/;
// Yalnız ز (U+06D8) taşıyan eski metin, yalnız lâzım taşıyan yeni metinle (14 âyet) aynı biçimdedir: belirsizde yeni
// metne dokunulmaz (eski cevapta o ز bugünkü gibi م görünür).
// Risale metinlerinin Arapçası da (erisale, risaleoku; en çok Hizbü'l-Kur'ân) aynı kodlamadadır: `risale` ile
// belirsizlik yoktur, ز de çevrilir. Metin veride değişmez, yalnız görüntü.
const RISALE_HAMDULLAH = /[\u06D6-\u06D8\u06DC\u06DF\u06E0\u06E2\u06E8\u06EB\u06EC\u069A]/;
function quranText(text, risale = false) {
  if (!HAMDULLAH_ONLY.test(text) && !(risale && /\u06D8/.test(text)) && !/(^|\s)[٠-٩]+\s/.test(text)) return text;
  return text.replace(/(^|\s)[٠-٩]+\s+(?=[\u0621-\u064A])/g, "$1")        // âyet başındaki cüz numarası
    .replace(/\u06D4([\u0621-\u064A])/g, "$1\u06D4")                       // 36:52: sekte elifin ardına
    .replace(/[\u06EA\u06DC\u06D8\u06D6\u06D7\u06E0\u06E2\u06DF\u06EC\u06EB\u06E8\u06D4\u069A\u202A\u202C]/g, (c) => HAMDULLAH[c]);
}

function inline(s, refs) {
  let t = esc(s);
  t = t.replace(/`([^`]+)`/g, "<code>$1</code>");
  t = t.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  t = t.replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>");
  t = t.replace(/\[\[[^\[\]\s]+\]\]/g, '<span class="isaret">◦</span>');        // akış sırasında: henüz numarasız
  if (refs) {
    t = t.replace(/\[(\d+)\]/g, (m, n) => {
      const src = refs.get(Number(n));
      if (!src) return m;
      const bad = src.problem ? " kotu" : "";
      return `<button type="button" class="ref${bad}" data-n="${n}" title="${esc(src.cite_as || "Adresi bulunamadı")}">[${num(src)}]</button>`;
    });
  }
  return t;
}

// ------------------------------------------------------------ konunun geçtiği yerler (A5.3, A5.4)

// Taramanın sonundaki tek liste: öbür kütüphaneler önce, Risale sonra; her liste 10'ar 10'ar açılır. Satıra dokununca
// sağ panelde o yerde kelimelerin geçtiği cümleler (konkordans), kelimeler işaretli; tefsirde âyet ve "Bu âyeti incele".
const PLACES_STEP = 10;

function placesHtml(data) {
  const lists = (data.lists || []).map((x) => {
    const rows = (x.rows || []).map((r, k) => {
      const why = [...(r.why || []), r.also || "", r.read ? "bu konuşmada okundu" : ""].filter(Boolean).join(" · ");
      const attrs = [`data-lib="${esc(x.lib)}"`, `data-ref="${esc(r.ref || "")}"`,
        r.id ? `data-id="${esc(r.id)}"` : "", r.units ? `data-units="${esc(r.units.join(","))}"` : "",
        r.verse ? `data-verse="${esc(r.verse)}"` : "", r.closest ? `data-closest="${esc(r.closest.join(","))}"` : ""]
        .filter(Boolean).join(" ");
      return `<li${k >= PLACES_STEP ? " hidden" : ""}${r.read ? ' class="okundu"' : ""}>`
        + `<a href="#" role="button" class="yer" ${attrs}><bdi>${esc(r.ref || r.id || "")}</bdi></a>`
        + (why ? ` <span class="yer-neden">${esc(why)}</span>` : "") + "</li>";
    }).join("");
    const left = (x.rows || []).length - PLACES_STEP;
    const more = left > 0 ? `<button type="button" class="yer-daha">${moreLabel(left)}</button>` : "";
    const cut = x.total > (x.rows || []).length
      ? `<p class="small">ve ${(x.total - x.rows.length).toLocaleString("tr-TR")} yer daha (listeye alınmadı)</p>` : "";
    return `<section class="yer-liste" data-q="${esc(x.query || "")}" data-kind="${esc(x.kind || "")}"><h5 dir="auto">${esc(x.title)}</h5>`
      + (x.summary || (x.words || []).length ? `<p class="small">${(x.words || []).length
        ? `Arapça kelimeler: <bdi dir="rtl">${esc(x.words.join("، "))}</bdi>${x.summary ? " · " : ""}` : ""}${esc(x.summary || "")}</p>` : "")
      + `<ol>${rows}</ol>${more}${cut}</section>`;
  }).join("");
  return `<details class="ek yerler" data-side="${esc(data.side || "")}"><summary dir="auto">${esc(data.title || "Konunun geçtiği yerler")}</summary>`
    + `<p class="small">${esc(data.note || "")}</p>${lists}</details>`;
}

function moreLabel(left) {
  return `${Math.min(PLACES_STEP, left)} yer daha göster (${left.toLocaleString("tr-TR")} kaldı)`;
}

function showMorePlaces(button) {
  const hidden = [...button.closest(".yer-liste").querySelectorAll("li[hidden]")];
  hidden.slice(0, PLACES_STEP).forEach((li) => { li.hidden = false; });
  const left = hidden.length - PLACES_STEP;
  if (left > 0) button.textContent = moreLabel(left); else button.remove();
}

function marked(text, marks) {           // cümle, kelimeleri <mark> içinde
  let out = "", at = 0;
  for (const [a, b] of marks || []) {
    if (a < at) continue;
    out += esc(text.slice(at, a)) + `<mark>${esc(text.slice(a, b))}</mark>`;
    at = b;
  }
  return out + esc(text.slice(at));
}

async function openPlace(button) {
  const lib = button.dataset.lib, ref = button.dataset.ref || "";
  els.dpath.textContent = ref;
  els.dsource.textContent = "";
  els.dbody.innerHTML = '<p class="small">Yükleniyor…</p>'; els.dtools.replaceChildren();
  els.sideList.hidden = true;
  els.sideText.hidden = false;
  els.back.hidden = false;
  els.sideTitle.textContent = button.closest(".yerler")?.dataset.side || "Konunun geçtiği yer";
  els.sideText.scrollTop = 0;
  setPanel("right", true);
  const share = SHARED ? `&paylasim=${encodeURIComponent(SHARED.id)}` : "";
  const kind = button.closest(".yer-liste")?.dataset.kind || "";
  const ready = {};                      // S21: önbellekteki tercümeler (Türkçe açıksa)
  let glossary = null;                   // S13.19.2: lügat (Risale metninde)
  panelReload = () => openPlace(button);
  try {
    const parts = [];
    if (lib === "hadis") {                             // rivayet: metnin kendisi
      const data = await api(`metin?id=${encodeURIComponent(button.dataset.id)}${share}${trParam()}`);
      Object.assign(ready, data.translations || {});
      if (data.section_ref) els.dpath.textContent = data.section_ref;
      for (const s of data.sentences || []) parts.push(sentenceP(s, esc(s.text), lib));
    } else if (kind === "passage") {                   // hadis ve âyet çalışmasının eki: yerin kendi metni
      const data = await api(`metin?id=${encodeURIComponent(button.dataset.id)}${share}${trParam()}${lgParam()}`);
      Object.assign(ready, data.translations || {});
      glossary = data.lugat || glossary;
      if (data.section_ref) els.dpath.textContent = data.section_ref;
      for (const s of data.sentences || []) {
        parts.push(sentenceP(s, s.target ? `<mark>${esc(s.text)}</mark>` : esc(s.text), lib));
        for (const r of s.refs || []) {
          const line = [r.line, r.meal ? `nâşirin meali: ${r.meal}` : ""].filter(Boolean).join(" · ");
          if (line) parts.push(`<p class="${mealClass(line)}">${esc(line)}</p>`);
        }
      }
      if (data.note) parts.push(`<p class="small">${esc(data.note)}</p>`);
    } else {
      const q = button.closest(".yer-liste").dataset.q || "";
      const ids = button.dataset.units || button.dataset.id || "";
      const data = await api(`yerler?lib=${encodeURIComponent(lib)}&id=${encodeURIComponent(ids)}`
        + `&q=${encodeURIComponent(q)}`
        + (button.dataset.closest ? `&closest=${encodeURIComponent(button.dataset.closest)}` : "")
        + (button.dataset.verse ? `&verse=${encodeURIComponent(button.dataset.verse)}` : "") + share + trParam()
        + (lib === "risale" ? lgParam() : ""));
      Object.assign(ready, data.translations || {});
      glossary = data.lugat || glossary;
      if (data.verse) {
        for (const s of data.verse.sentences || []) {
          parts.push(`<p class="cumle ayet" dir="auto">${esc(s.text)}</p>`);
          for (const r of s.refs || []) if (r.line) parts.push(`<p class="${mealClass(r.line)}">${esc(r.line)}</p>`);
        }
      }
      if (button.dataset.verse && !SHARED && KIPLER.some((k) => k.id === "ayet")) {
        parts.push(`<p><button type="button" class="yer-incele" data-ref="${esc(ref)}">Bu âyeti incele</button></p>`);
      }
      if ((data.closest || []).length) {
        parts.push('<h5>Anlamca en yakın cümleler</h5>');
        for (const s of data.closest) parts.push(sentenceP(s, esc(s.text), lib));
      }
      const groups = (data.groups || []).filter((g) => (g.sentences || []).length);
      if (groups.length) parts.push(`<h5>Kelimelerin geçtiği cümleler</h5>`);
      for (const g of groups) {
        if (groups.length > 1 || lib !== "risale") {
          parts.push(`<p class="small">${(g.ref || g.id).split(" › ").map((x) => `<bdi>${esc(x)}</bdi>`).join(" › ")}</p>`);
        }
        for (const s of g.sentences) parts.push(sentenceP(s, marked(s.text, s.marks), lib));
        if (g.more) parts.push('<p class="small">Burada daha çok cümle var, ilk 20 cümle gösterildi.</p>');
      }
      if (!groups.length && !(data.closest || []).length && !data.verse) {
        parts.push('<p class="small">Bu yer kelimeyle değil anlamca yakınlığıyla listede, kelimelerin geçtiği cümle yok.</p>');
      }
    }
    els.dbody.innerHTML = parts.join("") || '<p class="small">Metin yok.</p>';
    translationBar(null, ready);
    lugatBar(kind === "passage" || lib === "risale", glossary);
    const first = kind === "passage" && els.dbody.querySelector("mark");
    if (first) first.scrollIntoView({ block: "center" });
  } catch (e) {
    els.dbody.innerHTML = `<p class="hata">${esc(e.message)}</p>`;
  }
}

// S23.3: akışta satırda tek başına duran âyet işaretinin yerine âyet ve meali (sunucunun `verse` olayı); satır bitmeden
// konmaz (ardından yazı gelirse işaret cümlenin içindedir, "◦" kalır). Son biçim ve numara `done` ile gelir.
function withVerses(text, verses) {
  if (!Object.keys(verses).length) return text;
  const lines = text.split("\n");
  return lines.map((line, i) => {
    if (i === lines.length - 1) return line;
    const m = line.match(/^[\s>*_]*\[\[(kuran:[^\[\]\s]+)\]\][\s*_.]*$/);
    return m && verses[m[1]] ? `\n${verses[m[1]]}\n` : line;
  }).join("\n");
}

// B22 (1): âyetin Vakıf meali (`ayet_isareti.MEAL`) metnin boyu ve rengiyle okunur; Risale'deki nâşir mealleri küçük
const VAKIF_MEAL = "Türkiye Diyanet Vakfı meali";
const mealClass = (line) => (line.startsWith(VAKIF_MEAL) ? "meal vakif" : "meal");

function markdown(text, refs) {
  const lines = text.replace(/\r/g, "").split("\n");
  const out = [];
  let i = 0;
  const para = [];
  const flush = () => {
    if (para.length) out.push(`<p dir="auto">${para.map((l) => inline(l, refs)).join("<br>")}</p>`);
    para.length = 0;
  };
  while (i < lines.length) {
    const line = lines[i];
    let m;
    if (!line.trim()) { flush(); i++; continue; }
    if ((m = line.match(/^(#{1,6})\s+(.*)$/))) {
      flush();
      const level = Math.min(4, m[1].length + 1);
      out.push(`<h${level} dir="auto">${inline(m[2], refs)}</h${level}>`);
      i++; continue;
    }
    if (/^\s*(-{3,}|\*{3,})\s*$/.test(line)) { flush(); out.push("<hr>"); i++; continue; }
    if (/^:::yerler\s*$/.test(line)) {                // A5.3: konunun geçtiği yerler (tek liste, 10'ar 10'ar)
      flush();
      const block = [];
      i++;
      while (i < lines.length && !/^:::\s*$/.test(lines[i])) { block.push(lines[i]); i++; }
      i++;
      try { out.push(placesHtml(JSON.parse(block.join("\n")))); } catch { /* bozuk blok gösterilmez */ }
      continue;
    }
    if ((m = line.match(/^:::ek\s+(.*)$/))) {          // S13.13: kapalı ek (taramanın bütün yerleri), sayfanın eki
      flush();
      const block = [];
      i++;
      while (i < lines.length && !/^:::\s*$/.test(lines[i])) { block.push(lines[i]); i++; }
      i++;
      out.push(`<details class="ek"><summary dir="auto">${inline(m[1], refs)}</summary>${markdown(block.join("\n"), refs)}</details>`);
      continue;
    }
    if (/^\s*>/.test(line)) {
      flush();
      const block = [];
      while (i < lines.length && /^\s*>/.test(lines[i])) { block.push(lines[i].replace(/^\s*>\s?/, "")); i++; }
      // bloğun altındaki yalnız işaretli/numaralı satır bloğa katılır
      if (i < lines.length && /^\s*(\[\[[^\]]+\]\]|\[\d+\])(\s*(\[\[[^\]]+\]\]|\[\d+\]))*\s*$/.test(lines[i])) {
        block[block.length - 1] += " " + lines[i].trim(); i++;
      }
      // B9: âyet bloğu (yalnız Kur'ân kaynağına giden numara) Türk hattının işaretlerini çizen yazı tipiyle
      const nums = refs ? block.join(" ").match(/\[\d+\]/g) || [] : [];
      const libs = nums.map((x) => refs.get(Number(x.slice(1, -1)))?.library || "risale");
      const risale = libs.length && libs.every((l) => l === "risale") && RISALE_HAMDULLAH.test(block.join(" "));
      const quran = (nums.length && libs.every((l) => l === "kuran")) || risale;
      const body = quran ? block.map((x) => quranText(x, risale)) : block;
      out.push(`<blockquote${quran ? ' class="kuran"' : ""}>${markdown(body.join("\n"), refs)}</blockquote>`);
      continue;
    }
    if (/^\s*([-*+]|\d+[.)])\s+/.test(line)) {
      flush();
      const ordered = /^\s*\d+[.)]/.test(line);
      const items = [];
      while (i < lines.length && /^\s*([-*+]|\d+[.)])\s+/.test(lines[i])) {
        let item = lines[i].replace(/^\s*([-*+]|\d+[.)])\s+/, ""); i++;
        while (i < lines.length && /^\s{2,}\S/.test(lines[i]) && !/^\s*([-*+]|\d+[.)])\s+/.test(lines[i])) {
          item += " " + lines[i].trim(); i++;
        }
        items.push(`<li dir="auto">${inline(item, refs)}</li>`);
      }
      out.push(ordered ? `<ol>${items.join("")}</ol>` : `<ul>${items.join("")}</ul>`);
      continue;
    }
    para.push(line); i++;
  }
  flush();
  return out.join("\n");
}

// ------------------------------------------------------------ görünüm (bu cihazda)

function stored(key) {
  try { return JSON.parse(localStorage.getItem(key)) || {}; } catch { return {}; }
}
function store(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* yok */ }
}

const look = { tema: "", boyut: "", ...stored(LOOK) };
function applyLook() {
  const root = document.documentElement;
  for (const k of ["tema", "boyut"]) {
    if (look[k]) root.dataset[k] = look[k]; else delete root.dataset[k];
  }
}
applyLook();

// ------------------------------------------------------------ panel genişlikleri (S13.2)

const SIZE = { left: { def: 272, min: 200, max: 440 }, right: { def: 380, min: 280, max: 720 } };
const MIN_MIDDLE = 420;                 // sohbetin en dar hâli
const widths = { left: SIZE.left.def, right: SIZE.right.def, ...stored(WIDTHS) };

function clampWidth(which, w) {
  const other = which === "left" ? "right" : "left";
  const otherDocked = docked[other].matches && panels[other] ? widths[other] : 0;
  const room = window.innerWidth - otherDocked - MIN_MIDDLE;
  return Math.round(Math.max(SIZE[which].min, Math.min(SIZE[which].max, room, w)));
}

function applyWidths() {
  const root = document.documentElement.style;
  root.setProperty("--sol-w", `${widths.left}px`);
  root.setProperty("--yan-w", `${widths.right}px`);
  for (const [which, handle] of [["left", $("ayir-sol")], ["right", $("ayir-yan")]]) {
    handle.setAttribute("aria-valuenow", widths[which]);
    handle.setAttribute("aria-valuemin", SIZE[which].min);
    handle.setAttribute("aria-valuemax", SIZE[which].max);
  }
}

function setWidth(which, w, save = true) {
  widths[which] = clampWidth(which, w);
  applyWidths();
  if (save) store(WIDTHS, { left: widths.left, right: widths.right });
}

function resizer(handle, which) {
  // sol panel sağ kenarından, Kaynaklar sol kenarından büyür
  const sign = which === "left" ? 1 : -1;
  handle.addEventListener("pointerdown", (ev) => {
    if (ev.button !== 0) return;
    ev.preventDefault();
    handle.setPointerCapture(ev.pointerId);
    const startX = ev.clientX, startW = widths[which];
    handle.classList.add("suruklenen");
    document.body.classList.add("suruklenir");
    const move = (e) => setWidth(which, startW + sign * (e.clientX - startX), false);
    const up = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", up);
      handle.removeEventListener("pointercancel", up);
      handle.classList.remove("suruklenen");
      document.body.classList.remove("suruklenir");
      setWidth(which, widths[which]);
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", up);
    handle.addEventListener("pointercancel", up);
  });
  handle.addEventListener("dblclick", () => setWidth(which, SIZE[which].def));
  handle.addEventListener("keydown", (ev) => {
    const step = ev.shiftKey ? 48 : 16;
    const delta = { ArrowLeft: -step * sign, ArrowRight: step * sign }[ev.key];
    if (delta) { ev.preventDefault(); setWidth(which, widths[which] + delta); }
    else if (ev.key === "Home" || ev.key === "End") {
      ev.preventDefault();
      setWidth(which, ev.key === "Home" ? SIZE[which].min : SIZE[which].max);
    } else if (ev.key === "Enter") { ev.preventDefault(); setWidth(which, SIZE[which].def); }
  });
}

// ------------------------------------------------------------ paneller

function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html !== undefined) e.innerHTML = html;
  return e;
}

function prefs() {
  try { return { left: true, right: true, ...JSON.parse(localStorage.getItem(PANELS)) }; } catch { return { left: true, right: true }; }
}
const panels = { left: prefs().left, right: prefs().right };     // geniş ekranda tercih
const drawers = { left: false, right: false };                     // dar ekranda çekmece

function isOpen(which) { return docked[which].matches ? panels[which] : drawers[which]; }

function layout() {
  for (const which of ["left", "right"]) {
    const node = which === "left" ? els.left : els.side;
    node.classList.toggle("acik", isOpen(which));
  }
  document.body.classList.toggle("sol-yerinde", docked.left.matches && panels.left);
  document.body.classList.toggle("yan-yerinde", docked.right.matches && panels.right);
  els.leftOpen.setAttribute("aria-expanded", String(isOpen("left")));
  els.open.setAttribute("aria-expanded", String(isOpen("right")));
  els.shade.hidden = !((!docked.left.matches && drawers.left) || (!docked.right.matches && drawers.right));
  for (const which of ["left", "right"]) {          // pencere daraldıysa ya da öbür panel açıldıysa sığdır
    if (docked[which].matches && panels[which]) widths[which] = clampWidth(which, widths[which]);
  }
  applyWidths();
}

function setPanel(which, open) {
  if (docked[which].matches) {
    panels[which] = open;
    try { localStorage.setItem(PANELS, JSON.stringify(panels)); } catch { /* yok */ }
  } else {
    drawers[which] = open;
    if (open) drawers[which === "left" ? "right" : "left"] = false;     // tek çekmece
  }
  layout();
}

function closeDrawers() { drawers.left = drawers.right = false; layout(); }

// ------------------------------------------------------------ Kaynaklar

// S13.5: konuşmanın tek kaynakçası. Sunucu her cevabı kendi kaynakçasıyla (1'den) verir ve saklar; sayfa numaraları
// konuşma boyunca yeniden verir: kaynak ilk geçtiği yerde numarasını alır, sonra hep onunla anılır. Cevaplar yalnız
// sona eklendiği için önceki numaralar değişmez.
// S13.6: kaynak, bir bölümün kesintisiz bir parçasıdır. Aynı bölümde örtüşen ya da bitişik cümleler tek kaynakta
// (parça) birleşir, en çok PIECE_MAX cümle; hâşiye cümlesi, bölüm atfı ve doğrulanamayan alıntı birleşmez. Parça
// tıklanınca açılır; o atfın cümleleri koyu, parçanın öbürleri açık vurgulu. Liste bölüm başlıklarıyla gruplu.
// Numara ve parça kaynağın nesnesine yazılmaz (yerel kayda girmesin): `pieceOf`.
const PIECE_MAX = 8;
const pieceOf = new WeakMap();          // kaynak -> parça
let catalog = [];                       // parçalar, numara sırasıyla

function num(src) { const p = pieceOf.get(src); return p ? p.g : src.n; }

const SENTENCE_ID = /^(.+)\/[cp](\d{3,})(?:\.\.[cp](\d{3,}))?$/;   // A6: tefsirin parçası `…/p012`
const unitLetter = (id) => (String(id).match(/\/([cp])\d{3,}(?:\.\.|$)/) || [, "c"])[1];
const pad = (n) => String(n).padStart(3, "0");

function span(src) {                    // birleşebilen kaynakta {node, start, end}
  if (!src.id || src.problem || src.unverified) return null;
  const m = src.id.match(SENTENCE_ID);
  if (!m || /\/c\d{3,}\/[hs]\d+$/.test(m[1])) return null;          // hâşiye ve şerh cümlesi birleşmez
  return { node: m[1], start: Number(m[2]), end: Number(m[3] || m[2]), letter: unitLetter(src.id) };
}

function libHeader(src) {               // S13.17: künyesi tek parça olan kaynakta (hadis) başlık kütüphanenin adı
  return src.library && !(src.cite_as || "").includes(" › ") ? (src.library_title || libTitle(src.library))
    : splitCite(src.cite_as)[0];
}

function splitCite(cite) {              // "Yol › Bölüm › “İlk kelimeler…” ile başlayan 3 cümle" -> [yol, son parça]
  const i = (cite || "").lastIndexOf(" › ");
  return i < 0 ? [cite || "Adresi bulunamadı", ""] : [cite.slice(0, i), cite.slice(i + 3)];
}

function numberSources(turns = cur.turns) {    // S23.4: akışta geçici tur da eklenir
  catalog = [];
  const byKey = new Map();              // birleşmeyenler: kimlik -> parça
  turns.forEach((t, i) => {
    for (const src of t.sources || []) {
      const sp = span(src);
      let piece = null;
      if (sp) {
        piece = catalog.find((p) => p.node === sp.node && sp.start <= p.end + 1 && sp.end >= p.start - 1
          && Math.max(p.end, sp.end) - Math.min(p.start, sp.start) + 1 <= PIECE_MAX);
        if (piece) {
          if (sp.start < piece.start) { piece.start = sp.start; piece.first = src; }
          piece.end = Math.max(piece.end, sp.end);
        }
      } else {
        piece = byKey.get(src.id ? src.id + (src.problem || src.unverified ? "!" : "") : `#${i}:${src.n}`) || null;
      }
      if (!piece) {
        piece = { g: catalog.length + 1, node: sp && sp.node, start: sp && sp.start, end: sp && sp.end, letter: sp && sp.letter,
          first: src, header: libHeader(src), members: [], turns: [] };
        catalog.push(piece);
        if (!sp) byKey.set(src.id ? src.id + (src.problem || src.unverified ? "!" : "") : `#${i}:${src.n}`, piece);
      }
      piece.members.push(src);
      if (!piece.turns.includes(i)) piece.turns.push(i);
      pieceOf.set(src, piece);
    }
  });
}

function pieceId(piece) {               // parçanın metni istenirken
  if (!piece.node) return piece.first.id;
  const L = piece.letter || "c";
  return piece.start === piece.end ? `${piece.node}/${L}${pad(piece.start)}`
    : `${piece.node}/${L}${pad(piece.start)}..${L}${pad(piece.end)}`;
}

function pieceLabel(piece) {            // "“İlk kelimeler…”" ya da "“İlk kelimeler…” ile başlayan 3 cümle"
  if (piece.first.library && !(piece.first.cite_as || "").includes(" › ")) return piece.first.cite_as || "";
  const tail = splitCite(piece.first.cite_as)[1];
  if (!piece.node) return tail;
  const incipit = tail.replace(/ ile başlayan \d+ cümle$/, "");
  const count = piece.end - piece.start + 1;
  return count > 1 ? `${incipit} ile başlayan ${count} cümle` : incipit;
}

function pieceCite(piece) { const l = pieceLabel(piece); return l ? `${piece.header} › ${l}` : piece.header; }

function turnNote(turns) {              // "1. soruda", "1. ve 3. soruda", "1., 2. ve 4. soruda"
  const ns = turns.map((i) => `${i + 1}.`);
  return (ns.length > 1 ? `${ns.slice(0, -1).join(", ")} ve ${ns[ns.length - 1]}` : ns[0]) + " soruda";
}

// K4.1 (B18, 2026-12-06): sayfanın meal diye kabul ettiği tırnaktaki söz müellifin değil, nâşirin tercümesidir
const MEAL_NOTE = "tırnaktaki söz nâşirin meali";

function sourceList(pieces) {           // bölüm başlıklarıyla gruplu; gruplar ilk numaralarının sırasıyla
  const box = el("div", "kaynak-listesi");
  const groups = new Map();
  for (const p of pieces) {
    if (!groups.has(p.header)) groups.set(p.header, []);
    groups.get(p.header).push(p);
  }
  const names = new Set(pieces.map((p) => p.first.source_name).filter(Boolean));
  for (const [header, items] of groups) {
    const group = el("section", "kaynak-grup");
    group.append(el("h3", "", esc(header)));
    const ol = el("ol");
    for (const p of items) {
      const s = p.first;
      const bad = p.members.some((m) => m.problem);
      const li = el("li");
      const b = el("button", "kaynak" + (bad ? " kotu" : ""));
      b.type = "button";
      b.dataset.g = p.g;
      const label = pieceLabel(p) || "Bölümün tamamı";
      const meta = [names.size > 1 && s.source_name ? `Kaynak: ${esc(s.source_name)}` : "",
        p.members.some((m) => m.publisher_meal) ? MEAL_NOTE : "",      // K4.1 (B18)
        cur.turns.length > 1 ? turnNote(p.turns) : ""].filter(Boolean).join(" · ");
      b.innerHTML = `<span class="no">[${p.g}]</span><span class="yol-metin">${esc(label)}</span>`
        + (meta ? `<span class="kaynak-adi">${meta}</span>` : "");
      li.append(b);                      // âyet ve hadis satırları listede değil, metin panelinde (S13.7)
      if (bad) li.append(el("div", "uyari", "⚠ Bu alıntı eserlerin metniyle doğrulanamadı."));
      ol.append(li);
    }
    group.append(ol);
    box.append(group);
  }
  if (names.size === 1) box.append(el("p", "kaynak-adi", `Kaynak: ${esc([...names][0])}`));
  return box;
}

function turnPieces(sources) {
  return [...new Set((sources || []).map((s) => pieceOf.get(s)).filter(Boolean))].sort((a, b) => a.g - b.g);
}

// K12.1 (B18, 2026-12-06): Türkçe olmayan cevabın altında başlık okuyucunun dilinde (`cite_dili.HEADINGS`)
const HEADINGS = { tr: "Kaynaklar", en: "Sources", ar: "المصادر" };

function renderSources(box, sources, lang) {    // cevabın altında (Kaynaklar paneli yerinde açık değilse görünür)
  if (!sources || !sources.length) return;
  const wrap = el("div", "kaynaklar");
  wrap.append(el("h4", "", HEADINGS[lang] || "Kaynaklar"));
  wrap.append(sourceList(turnPieces(sources)));
  box.append(wrap);
}

function renderSide() {                          // konuşmanın tek kaynakçası (S13.5, S13.6)
  els.sideList.innerHTML = "";
  if (catalog.length) els.sideList.append(sourceList(catalog));
  else els.sideList.innerHTML = SIDE_EMPTY;
  els.count.textContent = catalog.length;
  els.count.hidden = !catalog.length;
}

function showList() {
  els.sideText.hidden = true;
  els.sideList.hidden = false;
  els.back.hidden = true;
  els.sideTitle.textContent = "Kaynaklar";
}

// ------------------------------------------------------------ yeni konuşma: örnek sorular (S13.3)

// S22 (kullanıcının kararı, 2026-12-01): iki liste. Genel liste herkesin sorabileceği sorulardır (kütüphanelerin
// hepsinden: kelâm, ahlâk, belâgat, hadis, âyet); Risale-i Nur'la uğraşanların bilebileceği sorular (bölüm adları,
// temsiller, müellifin hayatı) yalnız Risale listesindedir: Risale sayfasında ve genel sayfada "Risale-i Nur'dan"
// modu açıkken. Genel listenin 100 sorusu 156 adaydan seçildi: hepsi abonelikle soruldu (Haiku, dört kütüphane),
// cevaplar puanlandı, en iyileri kaldı (KAYIT.md › S22; adaylar ve puanlar data/interim/ornek-sorular/).
// Kipin adını taşıyan grup o kipi seçer (Konu taraması); öbürleri okuyucunun kalıcı seçimiyle (Otomatik ya da Risale).
const EXAMPLES = [
  ["Konu taraması", ["Risale-i Nur'da şefkat hangi eserlerde, nasıl anlatılır?",
    "Tevekkül hangi risalelerde işlenir?", "Haşir meselesi hangi eserlerde ele alınır?",
    "İhlas hangi risalelerde işlenir?"]],
  ["Bugünün diliyle", ["Hayatı anlamsız bulan birine Risale ne söyler?",
    "Ümitsizliğe düşen birine ne tavsiye edilir?", "Yalnızlık duygusuyla nasıl baş edilir?",
    "Gençliğini boşa harcadığını düşünen birine Risale ne söyler?",
    "Yaşlılığın hüznüne Risale nasıl teselli verir?"]],
  ["Bir bölümü anlamak", ["Onuncu Söz'ün Dokuzuncu Hakikati'ni sade bir dille özetler misin?",
    "Hastalar Risalesi'nin ilk devalarını özetler misin?",
    "Yirmi Üçüncü Söz imanın insana ne kazandırdığını nasıl anlatır?", "İhlas Risalesi'nin düsturları nelerdir?",
    "Otuzuncu Söz'deki ene bahsini sade anlatır mısın?"]],
  ["Temsiller", ["Birinci Söz'deki iki yolcu temsili neyi anlatır?",
    "Sekizinci Söz'deki kuyu temsilini açıklar mısın?", "Altıncı Söz'deki alışveriş temsili ne anlatır?",
    "Dördüncü Söz'deki yirmi dört altın temsili neyi anlatır?"]],
  ["Âyetler", ["Âyetü'l-Kürsî Risale-i Nur'da nerelerde geçer?",
    "Yâsîn Sûresi'nin son âyetleri hangi bağlamlarda anılır?",
    "“Her nefis ölümü tadacaktır” âyeti nerelerde geçer?"]],
  ["Kelimeler", ["“Mânâ-yı harfî” ne demek, Risale'de nasıl kullanılır?",
    "“Tefekkür” ile “tezekkür” arasında fark var mı?", "“Hiss-i kable'l-vuku” ne demektir?",
    "“Ene” ne demektir, Risale'de nasıl kullanılır?"]],
  ["Hadisler", ["“Bir saat tefekkür” hadisi Risale'de nerede geçer, kaynağı nedir?",
    "“Dünya âhiretin tarlasıdır” sözü nerede geçer, kaynağı ne?"]],
  ["Meseleler", ["Kader ile cüz-i ihtiyarî nasıl bağdaşır?", "Musibetler insan için neden hayır olabilir?",
    "Kur'ân'da tekrarlar neden var?", "Meleklerin varlığının delili nedir?"]],
  ["Müellifin hayatı", ["Eski Said'den Yeni Said'e geçiş nasıl anlatılır?", "Bediüzzaman Barla'da nasıl yaşadı?",
    "Risale-i Nur'un yazılışı nasıl başladı?"]],
  ["İbadetin hikmeti", ["Dokuzuncu Söz namaz vakitlerinin hikmetini nasıl anlatır?",
    "Ramazan Risalesi orucun hikmetlerini nasıl anlatır?"]],
  ["Esmâ-i Hüsnâ", ["Otuzuncu Lem'a hangi isimleri İsm-i Âzam diye anlatır?", "Rahîm ismi kâinatta nasıl görünür?"]],
];
// S14.5'ten (2026-11-28) beri genel sayfanın listesi; S22'de Risale'ye özgü gruplar (Bir bölümü anlamak, Temsiller)
// ve sorular Risale listesine geçti. E9.4 ve E10.5 (2026-12-02): Siyer genişledi, Fıkıh grubu açıldı (aynı usulle
// sorulup puanlandı; data/interim/ornek-sorular/puan-e9-*.json).
const EXAMPLES_GENERAL = [
  ["Konu taraması", ["Şefkat konusu kaynaklarda nasıl işlenir?", "Tevekkül hangi eserlerde anlatılır?",
    "Sabır hakkında neler söylenmiş?", "Şükür konusu nerelerde ele alınır?", "Kanaat hakkında neler söylenmiş?",
    "Ölüm konusu hangi eserlerde anlatılır?", "Kardeşlik konusu nerelerde anlatılır?",
    "Rızık konusu kaynaklarda nasıl ele alınır?", "İsraf konusu nasıl ele alınır?"]],
  ["Bugünün diliyle", ["Yaşlılığın hüznüne nasıl teselli bulunur?", "Evladını kaybeden biri nasıl teselli bulur?",
    "Hastalıkta sabretmek için ne düşünmeli?", "Ölüm korkusu nasıl yenilir?",
    "Yalnızlık hissine kaynaklar nasıl teselli verir?", "Öfkeyi yenmek hakkında neler söylenmiş?",
    "Kaygı ve endişeye karşı kaynaklar ne tavsiye eder?"]],
  ["Âyetler", ["Âyetü'l-Kürsî'yi müfessirler nasıl açıklar?", "“Her nefis ölümü tadacaktır” âyeti nasıl anlaşılmış?",
    "“Allah göklerin ve yerin nûrudur” âyeti nasıl açıklanmış?", "Fâtiha'daki “sırât-ı müstakîm” ne demektir?",
    "“Sabır ve namazla yardım isteyin” âyeti nasıl açıklanmış?",
    "“Kalpler ancak Allah'ı anmakla huzur bulur” âyeti ne anlatır?", "İhlâs Sûresi'ni müfessirler nasıl açıklar?",
    "“Biz insanı en güzel biçimde yarattık” âyeti nasıl anlaşılmış?",
    "“Allah'ın rahmetinden ümit kesmeyin” âyeti nasıl açıklanmış?",
    "“Cinleri ve insanları ancak bana kulluk etsinler diye yarattım” âyeti nasıl açıklanmış?",
    "“Şüphesiz güçlükle beraber bir kolaylık vardır” âyeti nasıl açıklanmış?",
    "Felak ve Nâs sûrelerini müfessirler nasıl açıklar?"]],
  ["Kelimeler", ["“Zühd” ne demektir?", "“Mârifet” ne demektir?", "“Fıtrat” kelimesi kaynaklarda nasıl açıklanır?",
    "“Tevhid” klasik eserlerde nasıl tarif edilir?", "“Nefs-i emmâre” ne demektir, nasıl anlatılır?",
    "“Hikmet” kelimesi kaynaklarda hangi anlamlarda geçer?", "“İhsan” kelimesi kaynaklarda nasıl tarif edilir?",
    "“Şükür” kelimesi nasıl tarif edilir?"]],
  ["Hadisler", ["“Ameller niyetlere göredir” hadisi hangi kitaplarda geçer?",
    "“Bir saat tefekkür” hadisinin kaynağı nedir?", "“Kolaylaştırın, zorlaştırmayın” hadisi hangi kitaplarda geçer?",
    "“Müslüman elinden ve dilinden emin olunan kimsedir” hadisi nerede geçer?",
    "“Cennet annelerin ayakları altındadır” sözü hadis mi?", "“Din nasihattir” hadisi hangi kitaplarda geçer?",
    "“Kişi sevdiğiyle beraberdir” hadisi nerede geçer?", "“Öfkelenme” tavsiyesinin geçtiği hadis hangi kitaplarda?",
    "“Hayâ imandandır” hadisi hangi kitaplarda geçer?"]],
  ["Meseleler", ["Kader ile cüz-i ihtiyarî nasıl bağdaşır?", "Musibetler insan için neden hayır olabilir?",
    "Kur'ân'da tekrarlar neden var?", "Meleklerin varlığının delili nedir?", "Cehennem neden ebedîdir?",
    "Kötülükler neden yaratılmıştır?", "Dua neden kabul olmuyor gibi görünür?", "Ruh ölümden sonra ne olur?"]],
  ["Kelâm", ["İman artar ve eksilir mi?", "Peygamberliğin delili nedir?", "Akıl ile nakil arasındaki ilişki nedir?",
    "Kaza ve kader kelâm kitaplarında nasıl tarif edilir?"]],
  ["Kalp ve ahlâk", ["İhlas nedir, nasıl kazanılır?", "Kibirden nasıl kurtulunur?", "Tevbe nasıl olur?",
    "Gıybetten nasıl korunulur?", "Hased nasıl tedavi edilir?", "Riyâ nedir, nasıl korunulur?",
    "Dilin âfetleri nelerdir?", "Dünya sevgisi neden zararlıdır?"]],
  ["Kur'ân'ın i'câzı", ["Kur'ân'ın i'câzı nedir?", "Belâgatte “nazm” ne demektir?",
    "Teşbih ile istiare arasındaki fark nedir?", "Kinaye nedir?", "Fesâhat ile belâgat arasındaki fark nedir?",
    "Kur'ân'ın üslûbu öbür sözlerden neden farklıdır?", "Hurûf-u mukattaa nedir?"]],
  ["İbadetin hikmeti", ["Ramazan orucunun hikmetleri nelerdir?", "Zekâtın hikmeti nedir?",
    "Haccın hikmetleri nelerdir?", "Abdestin manevî faydası nedir?", "Cemaatle namazın fazileti nedir?",
    "Namazdan sonraki tesbihat neden önemlidir?", "Namazın hikmetleri nelerdir?"]],
  ["Esmâ-i Hüsnâ", ["İsm-i Âzam nedir?", "Rahîm ismi kâinatta nasıl görünür?",
    "Allah'ın isimleri kâinatta nasıl tecelli eder?", "Allah'ın “Vedûd” ismi ne anlatır?",
    "“Hakem” ismi kâinatta nasıl görünür?"]],
  ["Tefekkür", ["Kâinat Allah'ın varlığına nasıl şahitlik eder?", "Gökyüzüne bakan insan ne düşünmeli?",
    "İnsan bedenindeki sanat neye işaret eder?", "Bir arıyı düşünmek insana ne öğretir?",
    "Yağmur nasıl bir rahmet eseridir?"]],
  ["Âhiret", ["Cennetin nimetleri nasıl anlatılır?", "Şefaat nedir?", "Haşir günü nasıl anlatılır?"]],
  ["Aile ve toplum", ["Anne babaya iyilik hakkında neler söylenmiş?", "Komşu hakkı nedir?",
    "Yetime iyilik hakkında neler söylenmiş?", "Akrabayı ziyaret (sıla-i rahim) hakkında neler söylenmiş?",
    "Misafire ikram hakkında neler söylenmiş?"]],
  ["Siyer", ["Hendek Savaşı'nda neler olmuştu?", "Hicret nasıl gerçekleşti?", "Mi'rac nasıl anlatılır?",
    "Mekke'nin fethi nasıl gerçekleşti?", "Müslümanlar Habeşistan'a neden hicret etti?",
    "Hz. Hatice'nin Peygamberimizin hayatındaki yeri nedir?", "Akabe biatleri nedir?"]],
  ["Fıkıh", ["Abdesti bozan şeyler mezheplere göre nelerdir?", "Nikâhın şartları mezheplere göre nelerdir?",
    "Haccın farzları mezheplerin kitaplarında nasıl sayılır?", "Kurban kimlere vâciptir, mezhepler ne der?",
    "Mezhepler neden farklı görüşlere varmıştır?"]],
];
// Her açılışta bu gruplardan biri hep vardır (tamamen rastgele seçimde altı kart bazen aynı türden çıkıyordu)
const EXAMPLES_ALWAYS = ["Bir bölümü anlamak", "Temsiller"];
const EXAMPLES_GENERAL_ALWAYS = ["Âyetler", "Hadisler"];
const EXAMPLE_COUNT = 6;
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const shuffle = (list) => {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
};

function renderExamples() {
  const box = $("ornekler");
  const risale = !GENEL || state.base === RISALE_ONLY;
  const all = risale ? EXAMPLES : EXAMPLES_GENERAL;
  const always = risale ? EXAMPLES_ALWAYS : EXAMPLES_GENERAL_ALWAYS;
  const fixed = all.filter(([label]) => always.includes(label));
  const rest = shuffle(all.filter(([label]) => !always.includes(label))).slice(0, EXAMPLE_COUNT - fixed.length);
  box.replaceChildren(...shuffle([...fixed, ...rest]).map(([label, questions]) => {
    const b = el("button", "ornek");
    b.type = "button";
    const q = pick(questions);
    b.dataset.q = q;
    // S13.12: kipin adını taşıyan kart o kipi seçer ("Konu taraması"); öbürleri serbest soru
    b.dataset.mode = (KIPLER.find((k) => !k.hidden && (k.title === label || k.base === label)) || { id: "" }).id;   // S14.4: genel sayfada ad farklı; S15.3: yoksa okuyucunun kalıcı seçimi
    b.append(el("span", "ornek-tur", esc(label)), el("span", "", esc(q)));
    return b;
  }));
  reserveExamples(all);
}

// B15.4 (kullanıcının isteği, 2026-12-02): örnekler değişince kutunun yüksekliği değişip ayna, başlık ve "Başka örnekler"
// kaymasın. Kutu, bu sette olabilecek en uzun kartlara göre yer ayırır: her sorunun kartı sütun genişliğinde ölçülür,
// en yükseği görünen satır sayısıyla çarpılır. Genişlik değişince yeniden. Dar ekranda sayfa ortalanmaz ve "Başka
// örnekler" kartların üstündedir (CSS): kartların altında kayacak bir şey yok, yer ayrılmaz.
function reserveExamples(all) {
  const box = $("ornekler");
  box.style.minHeight = "";
  if (matchMedia("(max-width: 599.98px)").matches) return;
  const cards = [...box.children].filter((c) => getComputedStyle(c).display !== "none");
  if (!cards.length) return;
  const width = cards[0].getBoundingClientRect().width;
  if (!width) return;                     // görünmüyor (konuşma açık): açılınca yeniden
  const cols = new Set(cards.map((c) => Math.round(c.getBoundingClientRect().left))).size;
  const rows = Math.ceil(cards.length / cols);
  const probe = el("button", "ornek");
  Object.assign(probe.style, { position: "absolute", visibility: "hidden", display: "flex", width: `${width}px`, left: "-9999px" });
  document.body.append(probe);
  let tallest = 0;
  for (const [label, questions] of all) {
    for (const q of questions) {
      probe.replaceChildren(el("span", "ornek-tur", esc(label)), el("span", "", esc(q)));
      tallest = Math.max(tallest, probe.getBoundingClientRect().height);
    }
  }
  probe.remove();
  const gap = parseFloat(getComputedStyle(box).rowGap) || 0;
  box.style.minHeight = `${Math.ceil(rows * tallest + (rows - 1) * gap)}px`;
}
const shownExamples = () => (!GENEL || state.base === RISALE_ONLY ? EXAMPLES : EXAMPLES_GENERAL);
let examplesWidth = 0;
addEventListener("resize", () => {
  const w = $("ornekler").getBoundingClientRect().width;
  if (w && Math.abs(w - examplesWidth) > 1) { examplesWidth = w; reserveExamples(shownExamples()); }
});
document.fonts?.ready.then(() => reserveExamples(shownExamples()));   // yazı tipi gelince kartlar büyüyebilir

// ------------------------------------------------------------ cevaplar

const SHOWN_STEPS = 5;                   // beklerken görünen son adımlar

// Canlı düğümü yeni çizime uydurur: aynı kalan düğümlere dokunmaz (fare rengi, seçim, açık ekler korunur), değişeni
// değiştirir, fazlasını siler. Yalnız akıştaki cevap için; küçük bir morphdom.
function morph(live, next) {
  const fresh = [...next.childNodes];
  for (let k = 0; k < fresh.length; k++) {
    const x = live.childNodes[k], y = fresh[k];
    if (!x) { live.appendChild(y); continue; }
    if (x.nodeType !== y.nodeType || x.nodeName !== y.nodeName) { x.replaceWith(y); continue; }
    if (x.nodeType === Node.TEXT_NODE) { if (x.data !== y.data) x.data = y.data; continue; }
    if (x.nodeType !== Node.ELEMENT_NODE) { x.replaceWith(y); continue; }
    if (!sameAttributes(x, y)) { x.replaceWith(y); continue; }
    if (x.innerHTML !== y.innerHTML) morph(x, y);
  }
  while (live.childNodes.length > fresh.length) live.lastChild.remove();
}

function sameAttributes(a, b) {
  if (a.attributes.length !== b.attributes.length) return false;
  for (const { name, value } of a.attributes) if (b.getAttribute(name) !== value) return false;
  return true;
}

// Cevap bitince tur kutusu son hâliyle değişir (adımlar katlanır, işaretler numara, âyetler metin olur). Okuyucunun
// baktığı yer kaymasın diye başı ekranda görünen ilk cevap bloğu yeni kutuda metninden bulunur ve aynı yükseklikte
// tutulur; bulunamazsa cevabın başı tutulur.
function replaceKeepingView(old, fresh) {
  const scroller = $("akis");
  const top = scroller.getBoundingClientRect().top;
  const key = (n) => (n.textContent || "").replace(/\[\d+\]|◦|\s+/g, "").slice(0, 80);
  const oldAnswer = old.querySelector(".cevap");
  let anchor = null, partly = null;       // başı ekranda görünen ilk blok; yoksa ekranın üstünde yarım kalan
  for (const n of oldAnswer ? oldAnswer.children : []) {
    const r = n.getBoundingClientRect();
    if (r.bottom <= top || !key(n)) continue;
    if (r.top >= top - 1) { anchor = n; break; }
    if (!partly) partly = n;
  }
  anchor = anchor || partly;
  const ref = anchor || oldAnswer || old;
  const before = ref.getBoundingClientRect().top;
  const wanted = anchor ? key(anchor) : "";
  old.replaceWith(fresh);
  const freshAnswer = fresh.querySelector(".cevap");
  let target = null;
  if (wanted && freshAnswer) {
    target = [...freshAnswer.children].find((n) => key(n) === wanted)
      || [...freshAnswer.children].find((n) => { const k = key(n); return k && (k.startsWith(wanted.slice(0, 30)) || wanted.startsWith(k.slice(0, 30))); });
  }
  if (!target) target = freshAnswer || fresh;
  const shift = target.getBoundingClientRect().top - before;
  if (shift) scroller.scrollTop += shift;
}

function stepList(steps, all = false) {
  const ol = el("ol", "adimlar");
  const shown = all ? steps : steps.slice(-SHOWN_STEPS);
  if (shown.length < steps.length) ol.append(el("li", "daha", `${steps.length - shown.length} adım daha`));
  for (const s of shown) ol.append(el("li", "", esc(s)));
  return ol;
}

function stepSummary(steps) {
  const d = el("details", "adim-ozet");
  const reads = steps.filter((s) => s.endsWith(" okunuyor")).length;
  d.append(el("summary", "", `${steps.length} adımda hazırlandı${reads ? ` · ${reads} yer okundu` : ""}`));
  d.append(stepList(steps, true));
  return d;
}

// S15.3: Otomatik bir kip seçtiyse cevabın başında söylenir; tek tıkla aynı soru serbest soru olarak sorulur
function autoNote(turn) {
  const p = el("p", "oto-not", esc(kipOf(turn.mode).with_title || kipTitle(turn.mode)) + " cevaplandı · ");
  const b = el("button", "oto-geri", "Serbest soru olarak sor");
  b.type = "button";
  if (SHARED) b.hidden = true;
  b.addEventListener("click", () => {
    if (busy) return;
    if (cur && cur.example) newConversation();
    state.mode = "serbest"; renderModes(); ask(turn.q);
  });
  p.append(b);
  return p;
}

function renderTurn(turn) {
  const box = el("section", "tur");
  const asked = el("div", "soru-balon", esc(turn.q));
  const tag = libraryTag(turn.libraries || [], turn.mode, !!turn.risale_off);      // S16.2: varsayılanda etiket yok, değilse tek ve kısa
  if (tag) asked.prepend(el("span", "kip-etiket", esc(tag)));
  if (turn.mode && !["serbest", "otomatik"].includes(turn.mode) && !turn.auto && kipTitle(turn.mode))
    asked.prepend(el("span", "kip-etiket", esc(kipTitle(turn.mode))));
  box.append(asked);
  if (turn.auto && turn.markdown) box.append(autoNote(turn));       // S15.3: Otomatik'in seçtiği kip
  if (turn.markdown && turn.steps && turn.steps.length) box.append(stepSummary(turn.steps));
  const answer = el("div", "cevap");
  box.append(answer);
  if (turn.markdown) {
    const refs = new Map((turn.sources || []).map((s) => [s.n, s]));
    answer.innerHTML = markdown(turn.markdown, refs);
    renderSources(box, turn.sources, turn.lang);
    if (turn.corrected) box.append(el("p", "alt-bilgi", "Alıntılar denetimde düzeltildi."));
    if (turn.model && state.models.length) box.append(el("p", "alt-bilgi model-bilgi", esc(modelLine(turn))));
    if (!turn.example) {
      const fb = feedbackBox(turn);
      fb.append(shareButton(turn));              // S24 (1): kendi satırında
      box.append(fb);
    }
  }
  box._turn = turn;
  return box;
}

// ------------------------------------------------------------ geri bildirim (S12.12)

function answerText(turn) {          // okuyucunun gördüğü cevap, düz metin: yalnız kullanıcı onaylarsa gönderilir
  const local = new Map((turn.sources || []).map((s) => [s.n, s]));     // sayfadaki numaralarla (S13.5)
  const text = turn.markdown.replace(/\[(\d+)\]/g, (m, n) => (local.has(Number(n)) ? `[${num(local.get(Number(n)))}]` : m));
  const lines = turnPieces(turn.sources).map((p) => `[${p.g}] ${pieceCite(p)}`        // parçalarıyla (S13.6)
    + (p.first.source_name ? ` (${p.first.source_name})` : "") + (p.members.some((m) => m.problem) ? " ⚠ doğrulanamadı" : "")
    + (p.members.some((m) => m.publisher_meal) ? ` (${MEAL_NOTE})` : ""));
  return text + (lines.length ? `\n\n${HEADINGS[turn.lang] || "Kaynaklar"}\n` + lines.join("\n") : "");
}

// S13.4: seçim tıklanınca gider; not yazmayı bırakınca (ya da kutudan çıkınca) ve onay kutusu değişince aynı kayıt
// güncellenir (`fid`, sunucunun verdiği numara). Gönder düğmesi yok. Sayfa yenilenince seçim görünür, değiştirilemez.
const NOTE_PAUSE = 1500;             // yazmayı bırakınca bu kadar sonra gider (ms)

// S26 (3) (kullanıcının kararları, 2026-12-11): 👍/👎'nin yerine "Aradığınızı buldunuz mu?" (Evet 1, Kısmen 0,
// Hayır -1), büyük ve okunur. Yalnız konuşmanın son cevabının altında sorulur: yeni soru sorulunca öncekinin altındaki
// soru kalkar (CSS `.tur:not(:last-child) .bulundu:not(.cevaplandi)`), cevaplanan soru "Teşekkürler" olur ve kalır.
// Seçince isteğe bağlı not ve "soruyu ve cevabı da gönder" kutusu açılır, yazılanlar kendiliğinden gider.
const FOUND = [[1, "Evet"], [0, "Kısmen"], [-1, "Hayır"]];

function feedbackBox(turn) {
  const wrap = el("div", "geri");
  const ask = el("div", "bulundu");
  ask.append(el("span", "bulundu-soru", "Aradığınızı buldunuz mu?"));
  const buttons = FOUND.map(([v, label]) => {
    const b = el("button", "bulundu-dugme", label); b.type = "button"; b.dataset.v = v;
    return b;
  });
  const status = el("span", "alt-bilgi geri-durum");
  status.setAttribute("aria-live", "polite");
  ask.append(...buttons, status);
  wrap.append(ask);
  const given = () => turn.feedback === 1 || turn.feedback === 0 || turn.feedback === -1;
  const mark = () => {
    for (const b of buttons) {
      const on = given() && Number(b.dataset.v) === turn.feedback;
      b.classList.toggle("secili", on); b.setAttribute("aria-pressed", String(on));
    }
    ask.classList.toggle("cevaplandi", given());
  };
  if (given() && !turn.fid) {                // önceki oturumda verilmiş
    mark(); for (const b of buttons) b.disabled = true;
    status.textContent = "Teşekkürler.";
    return wrap;
  }
  const owner = cur;
  let form = null, timer = null, last = "", queue = Promise.resolve();
  const current = () => ({ vote: turn.feedback, note: form ? form.querySelector("textarea").value.trim() : "",
    share: form ? form.querySelector("input").checked : false });
  const send = async () => {
    const now = current(), key = JSON.stringify(now);
    if (key === last) return;
    status.classList.remove("hata"); status.textContent = "Gönderiliyor…";
    try {
      const r = await api("geri-bildirim", { ...now, ...(turn.fid ? { id: turn.fid } : {}),
        ...(now.share ? { question: turn.q, answer: answerText(turn) } : {}),
        ...(owner.id && Number.isInteger(turn.n) ? { conversation: owner.id, n: turn.n } : {}) });
      if (typeof r.id === "number") turn.fid = r.id;
      last = key; turn.fnote = now.note; turn.fshare = now.share;
      if (owner === cur) saveLocal();
      status.textContent = now.note || now.share ? "Notunuz alındı. Teşekkürler." : "Teşekkürler.";
    } catch (e) {
      status.textContent = e.message; status.classList.add("hata");
      if (!turn.fid) { turn.feedback = null; mark(); }      // kayıt açılmadı: yeniden seçilebilsin
    }
  };
  const enqueue = () => { clearTimeout(timer); queue = queue.then(send); };   // sırayla: ilk kayıt numarasını alsın
  const openForm = () => {
    if (form) return;
    form = el("div", "geri-form");
    form.innerHTML = `<textarea rows="2" maxlength="1000" aria-label="Not"
      placeholder="İsterseniz not ekleyin: ne aradınız, ne eksik ya da yanlıştı? Yazdığınız kendiliğinden gönderilir."></textarea>
      <label class="alt-bilgi"><input type="checkbox"> Soruyu ve bu cevabı da gönder (yalnız bu cevap, ekip
      saklanan konuşmalarınızı okumaz, yalnız böyle gönderdiklerinizi okur)</label>`;
    const area = form.querySelector("textarea");
    area.value = turn.fnote || ""; form.querySelector("input").checked = !!turn.fshare;
    area.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(enqueue, NOTE_PAUSE); });
    area.addEventListener("blur", enqueue);
    form.querySelector("input").addEventListener("change", enqueue);
    ask.after(form);
  };
  const choose = (v) => {
    if (turn.feedback === v) return;
    turn.feedback = v; mark(); openForm(); enqueue();
  };
  if (given()) { mark(); openForm(); last = JSON.stringify(current()); }   // bu oturumda yeniden çizildi
  for (const b of buttons) b.addEventListener("click", () => choose(Number(b.dataset.v)));
  return wrap;
}

// ------------------------------------------------------------ paylaşım (S13.19.1, S24)

// Her cevabın altında "Bu cevabı paylaş" (S24 (1), kullanıcının kararı, 2026-12-11: düğmenin paylaşım olduğu belli
// olsun). Pencerede üç yol: bağlantı (kopyala, cihazın paylaş menüsü), WhatsApp (bağlantı oluşturulur, WhatsApp
// mesajı hazır açılır) ve Instagram (bağlantı almaz: alıntı kartı, S24 (2)). Bağlantıda konuşmanın bu cevaba kadarki
// kısmı ya da yalnız bu cevap donmuş bir kopya olarak paylaşılır. Saklanan konuşmada sunucu turları kendisi okur;
// saklanmayanda tarayıcı sunucunun imzaladığı turları geri gönderir. Açılan bağlantı turda durur
// (`turn.shared[kapsam]`); hesapsızda kaldırma anahtarı da.
const SHARE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5M5 12v7a2 2 0 0 0 2 '
  + '2h10a2 2 0 0 0 2-2v-7"/></svg>';
const shareDlg = $("paylas");
let shareTurn = null, shareWay = "baglanti";

function shareButton(turn) {
  const row = el("div", "paylas-satir");
  const b = el("button", "paylas-dugme", `${SHARE_ICON}<span>Bu cevabı paylaş</span>`);
  b.type = "button";
  b.addEventListener("click", () => openShare(turn));
  row.append(b);
  return row;
}

function shareScope() {
  if (cur.turns.indexOf(shareTurn) <= 0) return "cevap";
  const c = shareDlg.querySelector('input[name="kapsam"]:checked');
  return c ? c.value : "konusma";
}

function shareStatus(text, bad = false) {
  const s = $("paylas-durum");
  s.textContent = text; s.classList.toggle("hata", bad);
}

function showShare() {
  const made = shareTurn && shareTurn.shared && shareTurn.shared[shareScope()];
  const link = shareWay === "baglanti", wa = shareWay === "whatsapp", card = shareWay === "instagram";
  for (const b of shareDlg.querySelectorAll(".paylas-yol")) {
    const on = b.dataset.yol === shareWay;
    b.classList.toggle("secili", on); b.setAttribute("aria-pressed", String(on));
  }
  $("paylas-kapsam").hidden = card || cur.turns.indexOf(shareTurn) <= 0;
  $("paylas-not").hidden = card;
  $("paylas-baglanti").hidden = !link;
  $("paylas-whatsapp").hidden = !wa;
  $("paylas-instagram").hidden = !card;
  $("paylas-sonuc").hidden = !made;
  $("paylas-olustur").hidden = !!made;
  if (made) $("paylas-adres").value = made.url;
  $("paylas-sistem").hidden = !(made && navigator.share);
  if (card) showCard();
}

function openShare(turn) {
  shareTurn = turn; shareWay = "baglanti";
  const i = cur.turns.indexOf(turn);
  if (i > 0) {
    $("paylas-sayi").textContent = `${i + 1} soru ve cevabı`;
    shareDlg.querySelector('input[value="konusma"]').checked = true;
  }
  shareStatus("");
  showShare();
  shareDlg.showModal();
}

// bağlantıyı açar (yoksa); açılanı ya da null döndürür
async function createShare() {
  const turn = shareTurn, scope = shareScope(), i = cur.turns.indexOf(turn);
  if (turn.shared && turn.shared[scope]) return turn.shared[scope];
  let body;
  if (cur.id && Number.isInteger(turn.n)) body = { scope, conversation: cur.id, n: turn.n };
  else {
    const list = scope === "cevap" ? [turn] : cur.turns.slice(0, i + 1);
    if (list.some((t) => !t.seal)) {
      shareStatus("Bu cevap paylaşılamıyor: paylaşım özelliğinden önce verilmiş. Soruyu yeniden sorup yeni cevabı "
        + "paylaşabilirsiniz.", true);
      return null;
    }
    body = { scope, turns: list.map((t) => ({ seal: t.seal, sig: t.sig })) };
  }
  $("paylas-olustur").disabled = $("paylas-wa").disabled = true;
  shareStatus("Bağlantı hazırlanıyor…");
  try {
    const r = await api("paylas", body);
    const made = { id: r.id, url: r.url, ...(r.key ? { key: r.key } : {}) };
    turn.shared = { ...(turn.shared || {}), [scope]: made };
    saveLocal();
    showShare();
    shareStatus(shareWay === "baglanti" ? "Bağlantı hazır. Kopyalayıp istediğiniz yere gönderebilirsiniz." : "");
    track("paylasim-baglanti");
    if (shareWay === "baglanti") $("paylas-adres").select();
    return made;
  } catch (e) {
    shareStatus(e.message, true);
    return null;
  } finally {
    $("paylas-olustur").disabled = $("paylas-wa").disabled = false;
  }
}

// S24 (1): WhatsApp. Pencere tıklama anında açılır (bağlantı hazırlanınca açılanı tarayıcı engeller), mesaj soruyla
// bağlantıyı taşır; bağlantının sonundaki `k=wa` gelişi kişisiz saydırır (S24 (3)). Göndermeden önce okuyucu
// mesajı WhatsApp'ta görür ve değiştirebilir.
async function shareWhatsApp() {
  const ready = shareTurn.shared && shareTurn.shared[shareScope()];
  const w = ready ? null : window.open("", "_blank");
  const made = ready || await createShare();
  if (!made) { if (w) w.close(); return; }
  const text = `${shareTurn.q.slice(0, 200)}\n${made.url}${made.url.includes("?") ? "&" : "?"}k=wa`;
  const url = `https://wa.me/?text=${encodeURIComponent(text)}`;
  track("paylasim-whatsapp");
  if (w) { w.opener = null; w.location.href = url; } else window.open(url, "_blank", "noopener");
  shareStatus("WhatsApp açıldı. Kime göndereceğinizi orada seçersiniz.");
}

$("paylas-olustur").addEventListener("click", createShare);
$("paylas-wa").addEventListener("click", shareWhatsApp);
for (const b of shareDlg.querySelectorAll(".paylas-yol")) {
  b.addEventListener("click", () => { shareWay = b.dataset.yol; shareStatus(""); showShare(); });
}
for (const r of shareDlg.querySelectorAll('input[name="kapsam"]')) r.addEventListener("change", () => { shareStatus(""); showShare(); });
$("paylas-kapat").addEventListener("click", () => shareDlg.close());
shareDlg.addEventListener("click", (ev) => { if (ev.target === shareDlg) shareDlg.close(); });
$("paylas-kopyala").addEventListener("click", async () => {
  const input = $("paylas-adres");
  track("paylasim-kopyala");
  try { await navigator.clipboard.writeText(input.value); shareStatus("Bağlantı kopyalandı."); }
  catch { input.select(); shareStatus("Bağlantıyı seçtik, kopyalayabilirsiniz."); }
});
$("paylas-sistem").addEventListener("click", () => {
  track("paylasim-sistem");
  navigator.share({ title: cur.title || "Sohbet", url: $("paylas-adres").value }).catch(() => {});
});
$("paylas-kaldir").addEventListener("click", async () => {
  const scope = shareScope(), made = shareTurn.shared && shareTurn.shared[scope];
  if (!made) return;
  try {
    await api("paylasim/sil", { id: made.id, ...(made.key ? { key: made.key } : {}) });
    delete shareTurn.shared[scope];
    saveLocal();
    showShare();
    shareStatus("Bağlantı kaldırıldı, artık açılmaz.");
  } catch (e) {
    shareStatus(e.message, true);
  }
});

// ------------------------------------------------------------ Instagram alıntı kartı (S24 (2))

// Kullanıcının kararı (2026-12-11): Instagram bağlantı almaz, alıntı ve kaynak satırıyla görsel kart paylaşılır.
// Kartta yalnız eserden birebir söz ve kaynağı durur, yapay zekânın sözü durmaz. Söz cevabın denetlenmiş
// Markdown'ından alınır: tek numaralı alıntı bloğu, kaynağı "doğrulanamadı" değil, bölüm atfı değil. Âyette altına
// Vakıf meali (adıyla) konur. Kart tarayıcıda çizilir (canvas), sunucuya bir şey gitmez; telefonda cihazın paylaş
// menüsü, olmazsa indirme. Çizim `drawCard`'da tek yerde: S28.6'nın şablonları aynı dili kullanır.
const CARD = { w: 1080, h: 1350, pad: 96, bg: "#f4ecd8", fg: "#3b2f20", muted: "#6b5b44", line: "#dccfb0",
  accent: "#7a4b2a", site: "chat.ayinedar.org", instagram: "" };     // Instagram adresi gelince (B22 (3)) yazılır
const CARD_MAX_WORDS = 120;
let cardItems = [], cardAt = 0;

function cardQuotes(turn) {
  const refs = new Map((turn.sources || []).map((s) => [s.n, s]));
  const lines = (turn.markdown || "").split("\n"), out = [];
  for (let i = 0; i < lines.length; i++) {
    if (!/^\s*>/.test(lines[i])) continue;
    const block = [];
    while (i < lines.length && /^\s*>/.test(lines[i])) { block.push(lines[i].replace(/^\s*>\s?/, "")); i++; }
    if (i < lines.length && /^\s*(\[\d+\]\s*)+$/.test(lines[i])) { block.push(lines[i]); i++; }
    const raw = block.join("\n");
    const nums = [...new Set((raw.match(/\[(\d+)\]/g) || []).map((x) => Number(x.slice(1, -1))))];
    if (nums.length !== 1 || /\[\[/.test(raw)) { i--; continue; }
    const src = refs.get(nums[0]);
    if (!src || src.unverified || src.problem || src.section || !src.cite_as) { i--; continue; }
    let text = raw.replace(/\s*\[\d+\]/g, "").replace(/\*\*|\*/g, "").replace(/\\([\\`*_{}[\]()#+\-.!"'])/g, "$1")
      .replace(/[ \t]+/g, " ").trim();
    const ends = text.match(/^["“«](.*)["”»]$/s);       // modelin bloğa koyduğu tırnak (kartın kendi tırnağı var)
    if (ends && !/["“”«»]/.test(ends[1])) text = ends[1].trim();
    if (!text || text.split(/\s+/).length > CARD_MAX_WORDS) { i--; continue; }
    let meal = "";
    if (src.library === "kuran") {                       // âyet bloğunun altındaki satır: "… · Vakıf meali: “…”"
      const next = lines.slice(i, i + 3).find((x) => x.trim());
      const m = next && next.match(/meali:\s*(.+)$/);
      if (m) meal = m[1].replace(/\s*\(\d[^)]*âyetler birlikte tercüme edilmiş\.\)\s*$/, "").trim();
    }
    out.push({ text: src.library === "kuran" ? quranText(text) : text, meal, src });   // sayfadaki gibi Türk hattı
    i--;
  }
  return out;
}

function wrapLines(ctx, text, width) {
  const out = [];
  for (const para of text.split(/\n+/)) {
    let line = "";
    for (const word of para.split(/\s+/).filter(Boolean)) {
      const next = line ? `${line} ${word}` : word;
      if (line && ctx.measureText(next).width > width) { out.push(line); line = word; } else line = next;
    }
    if (line) out.push(line);
  }
  return out;
}

const ARABIC_ONLY = /^[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿\s٠-٩﴾﴿.,:«»"'()-]+$/;
const LATIN_SERIF = '"Iowan Old Style", "Palatino Linotype", Palatino, Georgia, "Noto Serif", serif';

async function drawCard(canvas, item) {
  const { w, h, pad } = CARD, inner = w - 2 * pad;
  const quran = item.src.library === "kuran", arabic = ARABIC_ONLY.test(item.text);
  const qFont = quran ? '"Sohbet Kuran"' : `"Sohbet Naskh", ${LATIN_SERIF}`;
  try {
    await Promise.all([document.fonts.load('600 44px "Ayinedar Ad"', "Âyinedâr"),
      document.fonts.load(`40px ${qFont}`, item.text)]);
  } catch { /* yedek yazı tipiyle çizilir */ }
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = CARD.bg; ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = CARD.line; ctx.lineWidth = 3; ctx.strokeRect(40, 40, w - 80, h - 80);
  ctx.textBaseline = "alphabetic";
  // alt kısım: kaynak satırları, sonra ad ve adres (aşağıdan yukarı yerleşir)
  ctx.font = `30px ${LATIN_SERIF}`;
  const cite = wrapLines(ctx, item.src.cite_as, inner);
  const name = item.src.source_name || "";
  const by = [name ? `Kaynak: ${name}` : "", item.meal && !/Vakf/.test(name) ? "Meal: Türkiye Diyanet Vakfı" : ""]
    .filter(Boolean);
  const brandY = h - pad - 4;
  const citeTop = brandY - 96 - (cite.length * 42 + by.length * 36);
  ctx.fillStyle = CARD.line; ctx.fillRect(pad, citeTop - 44, 120, 3);
  ctx.textAlign = "left"; ctx.direction = "ltr";
  let y = citeTop;
  ctx.fillStyle = CARD.fg; ctx.font = `30px ${LATIN_SERIF}`;
  for (const l of cite) { ctx.fillText(l, pad, y); y += 42; }
  ctx.fillStyle = CARD.muted; ctx.font = `26px ${LATIN_SERIF}`;
  for (const l of by) { ctx.fillText(l, pad, y); y += 36; }
  ctx.fillStyle = CARD.accent; ctx.font = '600 44px "Ayinedar Ad", ' + LATIN_SERIF;
  ctx.fillText("Âyinedâr", pad, brandY);
  ctx.fillStyle = CARD.muted; ctx.font = `28px ${LATIN_SERIF}`; ctx.textAlign = "right";
  ctx.fillText(CARD.instagram ? `${CARD.site} · ${CARD.instagram}` : CARD.site, w - pad, brandY);
  // söz: üstteki tırnaktan kaynak çizgisine kadar sığan en büyük boy
  ctx.fillStyle = CARD.accent; ctx.textAlign = "left"; ctx.direction = "ltr";
  ctx.font = `140px ${LATIN_SERIF}`; ctx.fillText("“", pad - 8, pad + 110);
  const top = pad + 150, bottom = citeTop - 90;
  const layout = (size) => {
    ctx.font = `${size}px ${qFont}`;
    const q = wrapLines(ctx, item.text, inner), qLead = Math.round(size * (quran || arabic ? 1.85 : 1.42));
    let m = [], mSize = Math.max(26, Math.round(size * 0.62)), mLead = Math.round(mSize * 1.42);
    if (item.meal) { ctx.font = `${mSize}px ${LATIN_SERIF}`; m = wrapLines(ctx, item.meal, inner); }
    return { size, q, qLead, m, mSize, mLead, height: q.length * qLead + (m.length ? 36 + m.length * mLead : 0) };
  };
  let fit = null;
  for (let size = quran || arabic ? 66 : 60; size >= 26; size -= 2) { fit = layout(size); if (fit.height <= bottom - top) break; }
  y = top + Math.max(0, (bottom - top - fit.height) / 2) + fit.qLead * 0.8;
  ctx.fillStyle = CARD.fg; ctx.font = `${fit.size}px ${qFont}`;
  if (quran || arabic) { ctx.direction = "rtl"; ctx.textAlign = "right"; } else { ctx.direction = "ltr"; ctx.textAlign = "left"; }
  for (const l of fit.q) { ctx.fillText(l, quran || arabic ? w - pad : pad, y); y += fit.qLead; }
  if (fit.m.length) {
    y += 36 - fit.qLead + fit.mLead;
    ctx.direction = "ltr"; ctx.textAlign = "left"; ctx.fillStyle = CARD.muted; ctx.font = `italic ${fit.mSize}px ${LATIN_SERIF}`;
    for (const l of fit.m) { ctx.fillText(l, pad, y); y += fit.mLead; }
  }
}

function showCard() {
  cardItems = cardQuotes(shareTurn);
  const none = !cardItems.length;
  $("kart-yok").hidden = !none;
  $("kart-alan").hidden = none;
  if (none) return;
  cardAt = Math.min(cardAt, cardItems.length - 1);
  const pick = $("kart-secim");
  pick.innerHTML = "";
  pick.hidden = cardItems.length < 2;
  cardItems.forEach((it, i) => {
    const label = el("label", "");
    const r = el("input", ""); r.type = "radio"; r.name = "kart"; r.checked = i === cardAt;
    r.addEventListener("change", () => { cardAt = i; drawCard($("kart"), cardItems[cardAt]); });
    const words = it.text.split(/\s+/);
    label.append(r, el("span", "", esc(words.slice(0, 9).join(" ") + (words.length > 9 ? "…" : ""))));
    pick.append(label);
  });
  $("kart-paylas").hidden = !(navigator.canShare && navigator.canShare({ files: [new File([""], "a.png", { type: "image/png" })] }));
  drawCard($("kart"), cardItems[cardAt]);
}

function cardFile() {
  return new Promise((ok, fail) => $("kart").toBlob((b) => (b ? ok(new File([b], "ayinedar-alinti.png",
    { type: "image/png" })) : fail(new Error("Görsel hazırlanamadı."))), "image/png"));
}

$("kart-paylas").addEventListener("click", async () => {
  try {
    const file = await cardFile();
    track("paylasim-instagram");
    await navigator.share({ files: [file] });
    shareStatus("Instagram'ı seçip görseli paylaşabilirsiniz.");
  } catch (e) { if (e.name !== "AbortError") shareStatus(e.message, true); }
});
$("kart-indir").addEventListener("click", async () => {
  try {
    const file = await cardFile(), a = document.createElement("a");
    a.href = URL.createObjectURL(file); a.download = file.name;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    track("paylasim-instagram");
    shareStatus("Görsel indirildi. Instagram'da gönderi ya da hikâye olarak paylaşabilirsiniz.");
  } catch (e) { shareStatus(e.message, true); }
});

// Ayarlar › Konuşmalar: hesabın açtığı bağlantılar
async function renderShares() {
  const box = $("paylasimlar");
  if (GUEST) { box.closest(".paylasim-ayar").hidden = true; return; }
  box.innerHTML = '<li class="small">Yükleniyor…</li>';
  try {
    const { shares } = await api("paylasimlar");
    box.innerHTML = "";
    if (!shares.length) { box.append(el("li", "small", "Henüz bağlantı paylaşmadınız.")); return; }
    for (const s of shares) {
      const li = el("li", "");
      const a = el("a", "", esc(s.title)); a.href = s.url; a.target = "_blank"; a.rel = "noopener";
      const when = el("span", "small", ` · ${new Date(s.created * 1000).toLocaleDateString("tr-TR")} `);
      const del = el("button", "ghost tehlike", "Kaldır"); del.type = "button";
      del.addEventListener("click", async () => {
        del.disabled = true;
        try {
          await api("paylasim/sil", { id: s.id });
          li.remove();
          for (const t of cur.turns) {
            for (const k of Object.keys(t.shared || {})) if (t.shared[k].id === s.id) delete t.shared[k];
          }
          if (!box.children.length) box.append(el("li", "small", "Henüz bağlantı paylaşmadınız."));
        } catch (e) { del.disabled = false; li.append(el("span", "hata", ` ${esc(e.message)}`)); }
      });
      li.append(a, when, del);
      box.append(li);
    }
  } catch (e) {
    box.innerHTML = ""; box.append(el("li", "hata", esc(e.message)));
  }
}

// Paylaşılan sayfa: konuşma salt okunur, soldaki panel ve soru kutusu yok; sonda "Siz de sorun" ve "Bildir"
function startShared() {
  track("paylasilan-acildi");
  document.body.classList.add("paylasilan");
  panels.left = false;                   // tercih kaydedilmez
  layout();
  cur = { id: null, example: true, shared: true, title: SHARED.title,
    turns: SHARED.turns.map((t) => ({ ...t, example: true })) };
  renderAll();
  const day = new Date(SHARED.created * 1000).toLocaleDateString("tr-TR", { day: "numeric", month: "long", year: "numeric" });
  $("paylasim-tarih").textContent = day;
  $("paylasim-marka").hidden = false;
  $("paylasim-serit").hidden = false;
  $("paylasim-alt").hidden = false;
  $("paylasim-marka").href = `${P}?k=paylasim`;
  $("paylasim-sor").addEventListener("submit", (ev) => {        // S24 (3): sohbet açılır, soru kutuda hazır
    ev.preventDefault();
    const text = $("paylasim-soru").value.trim().slice(0, PREFILL_MAX);
    try { if (text) sessionStorage.setItem(PREFILL, text); } catch { /* yok */ }
    location.href = `${P}?k=paylasim`;
  });
  $("paylasim-bildir").addEventListener("click", async () => {
    const b = $("paylasim-bildir"), note = $("paylasim-bildir-durum");
    b.disabled = true;
    try {
      await api("paylasim/bildir", { id: SHARED.id });
      note.textContent = "Bildiriminiz ekibe ulaştı. Teşekkürler.";
    } catch (e) { b.disabled = false; note.textContent = e.message; }
  });
}

// ------------------------------------------------------------ açık konuşma

function renderTitle() {
  els.title.textContent = cur.title || "Yeni konuşma";
  if (!cur.id && !state.keep && cur.turns.length) {
    els.title.append(el("span", "gecici", "· yalnız bu tarayıcıda"));
  }
  document.title = `${cur.title ? cur.title + " · " : ""}Sohbet`;
}

function renderAll() {
  numberSources();
  els.list.innerHTML = "";
  cur.turns.forEach((t, i) => { const box = renderTurn(t); box._index = i; els.list.append(box); });
  els.empty.hidden = cur.turns.length > 0;
  renderSide();
  renderTitle();
  renderHistory();
  renderLibraries();
}

function setHash(id) {
  const want = id ? `#k/${id}` : "";
  if (location.hash !== want) history.replaceState(null, "", want || location.pathname + location.search);
}

// S13.23.4 (kullanıcının fikri ve kararları, 2026-11-27): yeni konuşma sayfasında ayna figürü (A, B renkli; C, D
// çizgi, rengini temadan alır) ve karşılama sözü her yeni konuşmada rastgele; sayfa açıkken kendiliğinden değişmez.
// Sözler yapay zekâya vasıf yüklemez, eserlerden söz aktarmaz; zamana bağlı olanlar o saatte ve günde havuza katılır.
const FIGURES = ["a", "b", "c", "d"];
const GREETINGS = ["Ne sormak istersiniz?", "Bugün hangi meseleye bakalım?", "Aklınızdaki soru nedir?",
  "Kütüphane açık, ne arıyorsunuz?", "Hangi bahsi okumak istersiniz?", "Bir âyet, bir hadis, bir mesele…",
  "Merak ettiğiniz bir mesele mi var?", "Hangi risaleden başlayalım?"];
function greetings(now = new Date()) {
  const pool = [...GREETINGS];
  const h = now.getHours();
  if (h >= 5 && h < 11) pool.push("Hayırlı sabahlar, bugün neyi okuyalım?");
  if (now.getDay() === 5) pool.push("Hayırlı Cumalar, ne sormak istersiniz?");
  return pool;
}
const welcomeLast = { figure: null, text: null };
const pickOther = (list, last) => {
  const choices = list.length > 1 ? list.filter((x) => x !== last) : list;
  return choices[Math.floor(Math.random() * choices.length)];
};
function renderWelcome() {
  const figure = pickOther(FIGURES, welcomeLast.figure), text = pickOther(greetings(), welcomeLast.text);
  Object.assign(welcomeLast, { figure, text });
  const box = $("ayna");
  box.className = `ayna ayna-${figure}`;
  box.style.setProperty("--ayna", `url("${P}static/ayna-${figure}.svg?v=${document.body.dataset.v}")`);
  $("karsilama").textContent = text;
}

function newConversation() {
  if (busy) return;
  renderWelcome();
  cur = { id: null, title: "", turns: [] };
  if (!state.keep) saveLocal();                          // geçici konuşmada "Yeni" eskisini siler
  setHash(null);
  showList();
  renderExamples();
  renderAll();
  if (!docked.left.matches) closeDrawers();
  focusInput();
}

async function openConversation(id, { push = true } = {}) {
  if (busy || !id) return;
  if (!docked.left.matches) closeDrawers();
  if (cur.id === id && !cur.example) return;
  els.list.innerHTML = '<p class="yukleniyor">Konuşma açılıyor…</p>';
  els.empty.hidden = true;
  try {
    const data = await api(`konusma?id=${encodeURIComponent(id)}`);
    cur = { id: data.id, title: data.title, turns: data.turns };
  } catch (e) {
    cur = { id: null, title: "", turns: [] };
    renderAll();
    els.list.innerHTML = `<p class="hata">${esc(e.message)}</p>`;
    els.empty.hidden = true;
    setHash(null);
    return;
  }
  if (push && location.hash !== `#k/${id}`) history.pushState(null, "", `#k/${id}`);
  showList();
  renderAll();
  const last = els.list.lastElementChild;
  if (last) last.scrollIntoView({ block: "start" });
}

window.addEventListener("popstate", () => {
  const m = location.hash.match(/^#k\/([\w-]+)$/);
  if (m) openConversation(m[1], { push: false });
  else if (location.hash === "#ornek") openExample({ push: false });
  else if (cur.id || cur.example) newConversation();
});

// ------------------------------------------------------------ sol panel: geçmiş konuşmalar

const GROUPS = [["Bugün", 0], ["Dün", 1], ["Son 7 gün", 7], ["Son 30 gün", 30], ["Daha eski", Infinity]];

function groupOf(ts) {
  const start = new Date(); start.setHours(0, 0, 0, 0);
  const days = Math.max(0, Math.ceil((start.getTime() / 1000 - ts) / 86400));
  return GROUPS.find(([, limit]) => days <= limit)[0];
}

function renderHistory() {
  els.history.innerHTML = "";
  {                                                     // S13.23.6: örnek konuşma hep en üstte
    const ul = el("ul", "ornek-liste");
    const li = el("li", cur.example ? "secili" : "");
    const open = el("button", "ac", `<span class="ornek-etiket">Örnek</span> ${esc(EXAMPLE_TITLE)}`);
    open.type = "button";
    open.title = "Sayfanın nasıl çalıştığını gösteren örnek konuşma";
    open.addEventListener("click", () => openExample());
    li.append(open);
    ul.append(li);
    els.history.append(ul);
  }
  if (GUEST) {
    els.history.append(el("p", "small bilgi", "Hesap açmadan kullanıyorsunuz. Hesap açarsanız konuşmalarınız saklanır."));
  } else if (!state.keep) {
    els.history.append(el("p", "small bilgi", "Saklama kapalı: yeni konuşmalar yalnız bu tarayıcıda durur. "
      + "Ayarlardan açabilirsiniz."));
  }
  if (!state.conversations.length) {
    if (state.keep) els.history.append(el("p", "small bilgi", "Konuşmalarınız burada listelenir."));
    return;
  }
  let group = null, ul = null;
  for (const c of state.conversations) {
    const g = groupOf(c.updated);
    if (g !== group) {
      group = g;
      els.history.append(el("h3", "", g));
      ul = el("ul");
      els.history.append(ul);
    }
    ul.append(historyItem(c));
  }
}

const PEN = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13.5 3.5l3 3L7 16H4v-3z"/></svg>';
const BIN = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 6h12M8 6V4h4v2M6 6l1 10h6l1-10"/></svg>';

function historyItem(c) {
  const li = el("li", c.id === cur.id ? "secili" : "");
  const open = el("button", "ac");
  open.type = "button";
  open.textContent = c.title;
  open.title = c.title;
  if (c.id === cur.id) open.setAttribute("aria-current", "page");
  open.addEventListener("click", () => openConversation(c.id));
  const tools = el("div", "islem");
  const pen = el("button", "ikon", PEN); pen.type = "button"; pen.setAttribute("aria-label", `Adını değiştir: ${c.title}`);
  pen.title = "Adını değiştir";
  const bin = el("button", "ikon", BIN); bin.type = "button"; bin.setAttribute("aria-label", `Sil: ${c.title}`);
  bin.title = "Sil";
  tools.append(pen, bin);
  li.append(open, tools);

  pen.addEventListener("click", () => {
    const input = el("input");
    input.value = c.title;
    input.maxLength = 80;
    input.setAttribute("aria-label", "Konuşmanın adı");
    li.replaceChildren(input);
    input.focus(); input.select();
    let done = false;
    const finish = async (saveIt) => {
      if (done) return; done = true;
      const title = input.value.trim();
      if (saveIt && title && title !== c.title) {
        try {
          await api("konusma/ad", { id: c.id, title });
          c.title = title;
          if (cur.id === c.id) { cur.title = title; renderTitle(); }
        } catch { /* eski ad kalır */ }
      }
      renderHistory();
    };
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") { ev.preventDefault(); finish(true); }
      else if (ev.key === "Escape") { ev.preventDefault(); ev.stopPropagation(); finish(false); }
    });
    input.addEventListener("blur", () => finish(true));
  });

  bin.addEventListener("click", () => {
    const ask = el("div", "onay");
    ask.append(el("span", "", "Silinsin mi?"));
    const yes = el("button", "dolu-tehlike", "Sil"); yes.type = "button";
    const no = el("button", "ghost", "Vazgeç"); no.type = "button";
    ask.append(yes, no);
    li.replaceChildren(ask);
    no.focus();
    no.addEventListener("click", renderHistory);
    yes.addEventListener("click", async () => {
      yes.disabled = true;
      try {
        await api("konusma/sil", { id: c.id });
        state.conversations = state.conversations.filter((x) => x.id !== c.id);
        if (cur.id === c.id) newConversation(); else renderHistory();
      } catch (e) {
        ask.replaceChildren(el("span", "hata", esc(e.message)));
        setTimeout(renderHistory, 2500);
      }
    });
  });
  return li;
}

async function refreshHistory() {
  if (GUEST) { renderHistory(); return; }               // S17.2: saklanan konuşma yok
  try { state.conversations = (await api("konusmalar")).conversations; } catch { /* liste eski kalır */ }
  const mine = cur.id && state.conversations.find((c) => c.id === cur.id);
  if (mine && mine.title !== cur.title) { cur.title = mine.title; renderTitle(); }    // başlığı sunucu koyar
  renderHistory();
}

// ------------------------------------------------------------ alt satır: günün kalan hakkı

// S17.2: hesapsız okuyucunun şeridi: hesap açma çağrısı; `message` sınır dolunca sunucunun iletisi. Hak sayısı
// söylenmez (kullanıcının kararı, 2026-11-29): okuyucu sınıra varınca hesap açar, hesapta kendi hakkını görür.
function renderGuest(message) {
  const box = $("misafir");
  if (!GUEST) { box.hidden = true; return; }
  box.hidden = false;
  box.classList.toggle("bitti", !!message);
  $("misafir-yazi").textContent = message || "Hesap açmadan kullanıyorsunuz. Hesap açarsanız konuşmalarınız saklanır.";
}

function renderQuota() {
  renderGuest();
  if (GUEST || state.questions === null || state.remaining === null) { els.quota.hidden = true; return; }   // misafirde şeritte
  els.quota.hidden = false;
  els.quota.textContent = `Bugünkü soru hakkı: ${state.remaining}/${state.questions}`;
  els.quota.classList.toggle("bitti", state.remaining <= 0);
  els.quota.title = state.remaining > 0 ? "Bugün sorabileceğiniz soru sayısı" : "Yarın yeniden sorabilirsiniz";
}

// ------------------------------------------------------------ ayarlar (S13.2: sekmeli)

const tabs = [...els.settings.querySelectorAll('[role="tab"]')];
function selectTab(tab, focus = false) {
  for (const t of tabs) {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
    $(t.getAttribute("aria-controls")).hidden = !on;
  }
  if (focus) tab.focus();
  tab.scrollIntoView({ block: "nearest", inline: "nearest" });   // dar ekranda sekmeler yana kayar
}
for (const tab of tabs) {
  tab.addEventListener("click", () => selectTab(tab));
  tab.addEventListener("keydown", (ev) => {
    const i = tabs.indexOf(tab);
    const next = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[ev.key];
    if (next === undefined) return;
    ev.preventDefault();
    selectTab(tabs[(next + tabs.length) % tabs.length], true);
  });
}
for (const name of ["tema", "boyut"]) {
  for (const input of els.settings.querySelectorAll(`input[name="${name}"]`)) {
    input.addEventListener("change", () => {
      if (!input.checked) return;
      look[name] = input.value;
      store(LOOK, look);
      applyLook();
    });
  }
}
$("genislik-sifirla").addEventListener("click", () => {
  widths.left = SIZE.left.def; widths.right = SIZE.right.def;
  try { localStorage.removeItem(WIDTHS); } catch { /* yok */ }
  layout();
});

// S17.2: hesapsız okuyucuda Hesap sekmesi kayıt ve girişe çağırır, saklama ayarı yok
function prepareGuestSettings() {
  const tab = $("ayar-hesap");
  tab.innerHTML = "";
  tab.append(el("h3", "", "Hesap açmadan kullanıyorsunuz"),
    el("p", "small", "Hesap açarsanız konuşmalarınız saklanır. Yalnız e-posta adresiniz gerekir."),
    el("p", "", `<a class="dugme" href="${P}kayit">Hesap oluşturun</a> <a href="${P}giris">Giriş</a>`));
  els.keep.disabled = true;
  els.keep.checked = false;
  if (els.keep.closest("label")) els.keep.closest("label").after(el("p", "small bilgi",
    "Konuşmalar hesap açınca saklanır. Şimdilik yalnız bu tarayıcıda durur."));
  els.wipe.hidden = true;
}

function openSettings(tabId) {
  els.keep.checked = state.keep && !GUEST;
  renderLibraryChoices();
  if (tabId) selectTab($(tabId));
  for (const name of ["tema", "boyut"]) {
    for (const input of els.settings.querySelectorAll(`input[name="${name}"]`)) input.checked = input.value === look[name];
  }
  els.wipeAsk.hidden = true; els.wipe.hidden = GUEST; els.settingsError.hidden = true;
  renderShares();
  els.settings.showModal();
}
els.settingsOpen.addEventListener("click", () => openSettings());
els.settingsClose.addEventListener("click", () => els.settings.close());
els.settings.addEventListener("click", (ev) => { if (ev.target === els.settings) els.settings.close(); });
els.keep.addEventListener("change", async () => {
  const want = els.keep.checked;
  els.keep.disabled = true;
  try {
    await api("ayarlar", { keep: want });
    state.keep = want;
    els.settingsError.hidden = true;
    if (!cur.id && !busy) newConversation(); else renderAll();
  } catch (e) {
    els.keep.checked = !want;
    els.settingsError.textContent = e.message; els.settingsError.hidden = false;
  } finally {
    els.keep.disabled = false;
  }
});
els.wipe.addEventListener("click", () => { els.wipe.hidden = true; els.wipeAsk.hidden = false; els.wipeNo.focus(); });
els.wipeNo.addEventListener("click", () => { els.wipeAsk.hidden = true; els.wipe.hidden = false; });
els.wipeYes.addEventListener("click", async () => {
  els.wipeYes.disabled = true;
  try {
    await api("konusma/sil", { all: true });
    state.conversations = [];
    try { localStorage.removeItem(KEY); } catch { /* yok */ }
    els.wipeAsk.hidden = true; els.wipe.hidden = false;
    if (!busy) { cur = { id: null, title: "", turns: [] }; newConversation(); }
    els.settingsError.hidden = true;
    els.settings.close();
  } catch (e) {
    els.settingsError.textContent = e.message; els.settingsError.hidden = false;
  } finally {
    els.wipeYes.disabled = false;
  }
});

// ------------------------------------------------------------ olaylar

function sourceOf(box, n) {
  return (box._turn.sources || []).find((s) => s.n === Number(n));
}

els.list.addEventListener("click", (ev) => {
  const box = ev.target.closest(".tur");
  if (!box || !box._turn) return;
  const place = ev.target.closest(".yer, .yer-daha");     // A5.3–A5.4: konunun geçtiği yerler
  if (place) {
    ev.preventDefault();
    if (place.classList.contains("yer-daha")) showMorePlaces(place); else openPlace(place);
    return;
  }
  let target = ev.target.closest(".ref, .kaynak");
  if (!target) {
    const quote = ev.target.closest("blockquote");
    if (quote) target = quote.querySelector(".ref");
  }
  if (!target) return;
  if (target.classList.contains("kaynak")) {           // cevabın altındaki liste: parçanın tamamı
    const piece = catalog.find((p) => p.g === Number(target.dataset.g));
    if (piece) openText(piece);
    return;
  }
  const src = sourceOf(box, target.dataset.n);
  if (src) openText(pieceOf.get(src) || null, src);
});

els.sideList.addEventListener("click", (ev) => {
  const b = ev.target.closest(".kaynak");
  if (!b) return;
  const piece = catalog.find((p) => p.g === Number(b.dataset.g));
  if (piece) openText(piece);
});
els.dbody.addEventListener("click", (ev) => {          // A5.4: "Bu âyeti incele" soruyu yazar, modu seçer; okuyucu gönderir
  const b = ev.target.closest(".yer-incele");
  if (!b) return;
  els.input.value = `${b.dataset.ref} âyetini incele`;
  els.input.dispatchEvent(new Event("input"));
  if (!docked.right.matches) closeDrawers();
  chooseMode("ayet");
});
els.back.addEventListener("click", showList);
els.open.addEventListener("click", () => {
  const open = !isOpen("right");
  if (open) { showList(); track("panel-acildi"); }
  setPanel("right", open);
});
els.close.addEventListener("click", () => setPanel("right", false));
els.leftOpen.addEventListener("click", () => setPanel("left", !isOpen("left")));
els.leftClose.addEventListener("click", () => setPanel("left", false));
els.shade.addEventListener("click", closeDrawers);
document.addEventListener("keydown", (ev) => {
  if (ev.key !== "Escape" || els.settings.open) return;
  if (!els.shade.hidden) closeDrawers();
  else if (!els.sideText.hidden) showList();
});
for (const mq of Object.values(docked)) mq.addEventListener("change", () => { drawers.left = drawers.right = false; layout(); });
let resizeFrame = 0;
window.addEventListener("resize", () => {
  if (!resizeFrame) resizeFrame = requestAnimationFrame(() => { resizeFrame = 0; layout(); });
});
resizer($("ayir-sol"), "left");
resizer($("ayir-yan"), "right");

// ------------------------------------------------------------ metin penceresi

async function openText(piece, focus) {  // parça; `focus` metindeki atfın kaynağıysa onun cümleleri koyu (S13.6)
  track("kaynak-acildi");
  const src = focus || piece.first;
  const cite = piece ? pieceCite(piece) : src.cite_as;
  els.dpath.textContent = cite || "Adresi bulunamadı";
  els.dsource.textContent = src.source_name ? `Kaynak: ${src.source_name}` : "";
  els.dbody.innerHTML = '<p class="small">Yükleniyor…</p>'; els.dtools.replaceChildren();
  els.sideList.hidden = true;
  els.sideText.hidden = false;
  els.back.hidden = false;
  els.sideTitle.textContent = `[${num(src)}]`;
  els.sideText.scrollTop = 0;
  for (const b of els.sideList.querySelectorAll(".kaynak.secili")) b.classList.remove("secili");
  const item = els.sideList.querySelector(`.kaynak[data-g="${num(src)}"]`);
  if (item) item.classList.add("secili");
  setPanel("right", true);
  const sp = focus ? span(focus) : null;
  // öbür kütüphanenin kaynağı önekli ("tefsir:ibnkesir/…"), metin ucunun cümleleri öneksiz gelir: önek atılarak
  // karşılaştırılır (yoksa tıklanan alıntının cümlesi de açık vurguda kalıyordu)
  const node = sp ? sp.node.replace(/^[a-z]+:/, "") : null;
  const strong = (id) => {               // atfın kendi cümlesi mi (yoksa parçanın öbür cümlesi)
    if (!sp) return true;
    const m = id.match(SENTENCE_ID);
    return !!m && m[1] === node && Number(m[2]) >= sp.start && Number(m[2]) <= sp.end;
  };
  const textId = piece ? pieceId(piece) : src.id;
  const textLib = (String(textId).match(/^(tefsir|hadis|klasik|kuran):/) || [, "risale"])[1];
  const token = ++panelToken;
  try {
    panelReload = () => openText(piece, focus);
    const data = await api(`metin?id=${encodeURIComponent(textId)}${trParam()}${textLib === "risale" ? lgParam() : ""}${sharedParam()}`);
    if (token !== panelToken) return;
    els.dpath.textContent = data.section_ref && piece && piece.node
      ? `${data.section_ref} › ${pieceLabel(piece)}` : data.section_ref || cite || "Adresi bulunamadı";
    els.dbody.replaceChildren();
    if (src.unverified) els.dbody.append(el("p", "uyari", "⚠ Alıntının sözleri bu cümlelerde ve eserlerin başka bir yerinde bulunamadı, cevabın gösterdiği yer bu."));
    const flow = tx("div", "");
    flow.id = "metin-akis";
    flow.append(readingNodes(data.sentences || [], textLib, strong));
    els.dbody.append(flow);
    if (!flow.childNodes.length) els.dbody.append(tx("p", "small", "Metin yok."));
    if (data.note) els.dbody.append(tx("p", "small", data.note));
    readOnButtons(textLib, data, token);
    translationBar(data.published, data.translations);
    lugatBar(textLib === "risale" && !String(textId).startsWith("kuran:"), data.lugat);
    const first = els.dbody.querySelector("mark:not(.acik)") || els.dbody.querySelector("mark");
    if (first) first.scrollIntoView({ block: "center" });
  } catch (e) {
    if (token === panelToken) els.dbody.innerHTML = `<p class="hata">${esc(e.message)}</p>`;
  }
}

function sharedParam() { return SHARED ? `&paylasim=${encodeURIComponent(SHARED.id)}` : ""; }

// ------------------------------------------------------------ devamını oku (S13.19.3)

// Kullanıcının kararları (2026-12-02): panel kaynağın önünü ve ardını okutur. Sunucu bir basışta bir okuma payı verir
// (Türkçe eserde yaklaşık 300, Arapçada 150 kelime; pay dolunca paragraf sonunda durur, cümle bölünmez; âyette en çok 5
// âyet, 80 kelime) ve bölüm sınırında yeni bölümün başlığıyla sürer (`metin?id=<ilk ya da son cümle>&yon=once|sonra`).
// Cümleler kaynağın paragraflarında akar; atıf birimi yine cümledir (her cümle kendi `p.cumle`'si). Hadiste devam yok (E7).
let panelToken = 0;

function readingNodes(sentences, lib, strong) {   // cümleler paragraflarında; bölüm değişince başlık
  const frag = document.createDocumentFragment();
  let group = null;
  for (const s of sentences) {
    if (s.heading && s.heading.length) { frag.append(tx("h5", "ara-baslik", s.heading.join(" › "))); group = null; }
    if (!group || !s.p || group.dataset.p !== s.p) {
      group = tx("div", "paragraf");
      group.dir = "auto";
      if (s.p) group.dataset.p = s.p;
      frag.append(group);
    }
    const ham = lib === "risale" && RISALE_HAMDULLAH.test(s.text || "");     // B9: Risale'nin Kur'ân işaretleri
    const body = esc(ham ? quranText(s.text, true) : s.text);
    const mark = !s.target ? body : strong(s.id) ? `<mark>${body}</mark>` : `<mark class="acik">${body}</mark>`;
    let html = sentenceP(s, mark, lib, ham ? " kuran" : "");
    for (const r of s.refs || []) {    // "Âyet: …" / "Hadis: … (doğrulanmadı)" ve nâşirin meali (S13.7)
      const line = [r.line, r.meal ? `nâşirin meali: ${r.meal}` : ""].filter(Boolean).join(" · ");
      if (line) html += `<p class="${mealClass(line)}">${esc(line)}</p>`;
    }
    if (s.hasiye && s.hasiye.length) html += hasiyeHtml(s.hasiye);
    if (group.childNodes.length) group.append(" ");
    group.insertAdjacentHTML("beforeend", html);
  }
  return frag;
}

// Bir cümlenin hâşiyeleri ve şerhi ayrı kutularda (kimliğin `…/h2/c003`, `…/s1/c001` kısmından): birden çok hâşiye
// "Hâşiye 1", "Hâşiye 2" (araçlardaki adlar); atfın kendi cümleleri koyu (`target`: hâşiyeye yapılan atıf).
function hasiyeHtml(list) {
  const groups = new Map();
  for (const h of list) {
    const key = String(h.id).replace(/\/c\d{3,}$/, "");
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(h);
  }
  const notes = [...groups.keys()].filter((k) => /\/h\d+$/.test(k)).length;
  let html = "";
  for (const [key, rows] of groups) {
    const m = key.match(/\/([hs])(\d+)$/);
    const label = m && m[1] === "s" ? "Şerh" : notes > 1 && m ? `Hâşiye ${m[2]}` : "Hâşiye";
    const body = rows.map((h) => (h.target ? `<mark>${esc(h.text)}</mark>` : esc(h.text))).join(" ");
    html += `<div class="hasiye" dir="auto">${label}: ${body}</div>`;
  }
  return html;
}

function joinParagraphs(a, b) {          // aynı paragrafın iki yükü tek paragrafta akar
  if (!a || !b || !a.classList?.contains("paragraf") || !b.classList?.contains("paragraf") || !a.dataset.p
      || a.dataset.p !== b.dataset.p) return;
  a.append(" ", ...b.childNodes);
  b.remove();
}

function readOnButtons(lib, data, token) {
  if (data.more_before === undefined) return;      // E7.6: hadiste de (aynı bâbın rivayetleri)
  const flow = $("metin-akis");
  const make = (dir) => {
    const b = tx("button", "devam-dugme", dir === "once" ? "↑ Öncesi" : "Devamı ↓");
    b.type = "button";
    b.id = `metin-${dir}`;
    b.addEventListener("click", () => readOn(lib, dir, token));
    return b;
  };
  const before = make("once"), after = make("sonra");
  before.hidden = !data.more_before;
  after.hidden = !data.more_after;
  flow.before(before);
  flow.after(after);
}

async function readOn(lib, dir, token) {
  const flow = $("metin-akis");
  const button = $(`metin-${dir}`);
  if (!flow || !button || button.disabled) return;
  const ids = [...flow.querySelectorAll("p.cumle[data-sid]")];
  const edge = dir === "once" ? ids[0] : ids[ids.length - 1];
  if (!edge) return;
  const label = button.textContent;
  button.disabled = true;
  button.textContent = "Yükleniyor…";
  button.parentElement.querySelector(`.devam-hata[data-dir="${dir}"]`)?.remove();
  try {
    const anchor = (lib === "risale" || lib === "kuran") ? edge.dataset.sid : `${lib}:${edge.dataset.sid}`;
    const data = await api(`metin?id=${encodeURIComponent(anchor)}&yon=${dir}${trParam()}`
      + `${lib === "risale" ? lgParam() : ""}${sharedParam()}`);
    if (token !== panelToken) return;
    const nodes = readingNodes(data.sentences || [], lib, () => false);
    const scroller = els.sideText;
    if (dir === "sonra") {
      const last = flow.lastElementChild;
      const firstNew = nodes.firstElementChild;
      flow.append(nodes);
      joinParagraphs(last, firstNew);
      button.hidden = !data.more_after;
    } else {
      const top = flow.firstElementChild;
      const lastNew = nodes.lastElementChild;
      // okuyucunun yeri kaymaz: eski ilk paragrafın ekrandaki yeri korunur (tarayıcının kendi kaydırma düzeltmesi
      // de olabilir, fark ölçülerek düzeltilir)
      const keep = top.firstElementChild || top;
      const before = keep.getBoundingClientRect().top;
      if (data.anchor_heading && data.anchor_heading.length && !top.matches("h5"))
        top.before(tx("h5", "ara-baslik", data.anchor_heading.join(" › ")));
      flow.prepend(nodes);
      joinParagraphs(lastNew, top);
      scroller.scrollTop += keep.getBoundingClientRect().top - before;
      button.hidden = !data.more_before;
    }
    if (data.lugat) panelGlossary = panelGlossary
      ? { ...panelGlossary, anahtar: { ...panelGlossary.anahtar, ...data.lugat.anahtar }, madde: { ...panelGlossary.madde, ...data.lugat.madde } }
      : data.lugat;
    if (!$("tercume-dugme") && trAll().length) translationBar(null, data.translations);
    else {
      for (const p of trAll()) if (data.translations && p.dataset.id in data.translations) trPut(p, data.translations[p.dataset.id]);
      trLabel();
    }
  } catch (e) {
    const err = tx("p", "hata small devam-hata", e.message);
    err.dataset.dir = dir;
    button.after(err);
  } finally {
    button.disabled = false;
    button.textContent = label;
  }
}

// ------------------------------------------------------------ tercüme (S21)

// Kullanıcının kararları (2026-11-30, PLANLAR S21): Kaynaklar panelindeki Arapça cümleler istenince Türkçesiyle. Okuyucu
// metinden bir yer seçer (seçim cümle sınırına genişler); seçmezse yalnız vurgulu (alıntılanan) cümleler (B15.3). Bir
// seferde en çok 8 cümle. Düğmeler panelin sabit başlığındadır (B15.2: `metin-araclar`). Metni sunucu
// kimlikten alır, tercüme her cümlenin altında "Yapay zekâ tercümesi" damgasıyla durur, kopyalanırken de damgası gider.
// Okuyucu bir kez çevirtince Türkçe açık kalır (tarayıcıda `TR_KEY`): panel açılırken önbellekteki tercümeler metinle
// gelir (`metin?tr=1`, hak düşmez); "Türkçesini gizle" kapatır. Risale'nin Arapça eserinde önce yayımlanmış Türkçesi.
const TR_MAX = 8;
const TR_KEY = "sohbet:tercume-acik";
const AR_LETTER = /[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]/;

function trOn() { try { return localStorage.getItem(TR_KEY) === "1"; } catch { return false; } }
function setTrOn(on) { try { if (on) localStorage.setItem(TR_KEY, "1"); else localStorage.removeItem(TR_KEY); } catch { /* yok */ } }
function trParam() { return trOn() ? "&tr=1" : ""; }

function isArabic(text) {
  const letters = [...text].filter((c) => /\p{L}/u.test(c));
  return letters.length > 0 && letters.filter((c) => AR_LETTER.test(c)).length / letters.length >= 0.5;
}

function sentenceP(s, inner, lib, extra = "") {   // panelin cümlesi: kimliği ve kütüphanesiyle (tercüme bunları gönderir)
  const tr = s.id && lib && lib !== "kuran" && isArabic(s.text || "") ? ` data-id="${esc(s.id)}" data-lib="${esc(lib)}"` : "";
  const sid = s.id && !String(s.id).includes("#") ? ` data-sid="${esc(s.id)}"` : "";    // "devamını oku"nun çapası
  const quran = lib === "kuran" ? " kuran" : "";                                      // B9: Kur'ân'ın yazı tipi
  return `<p class="cumle${extra}${quran}" dir="auto"${tr}${sid}>${inner}</p>`;
}

function tx(tag, cls, text) {            // el() HTML basar; burada yalnız düz metin
  const e = el(tag, cls);
  if (text !== undefined) e.textContent = text;
  return e;
}

// B15.2: sabit başlıkta uzun yol üç satıra kısalır, dokununca açılır
els.dpath.addEventListener("click", () => els.dpath.classList.toggle("acik"));

function trAll() { return [...els.dbody.querySelectorAll("p.cumle[data-id]")]; }
function trDone(p) { return !!p.dataset.tr; }

function trSelected() {                  // seçimin dokunduğu Arapça cümleler
  const sel = getSelection();
  if (!sel || sel.isCollapsed || !sel.rangeCount) return [];
  const range = sel.getRangeAt(0);
  if (!els.dbody.contains(range.commonAncestorContainer)) return [];
  return trAll().filter((p) => range.intersectsNode(p));
}

// Seçimsiz basışın hedefi ve düğmenin adı birlikte (ne yazıyorsa onu yapsın). B15.3 (kullanıcının kararı, 2026-12-02):
// seçim yoksa yalnız vurgulu (alıntılanan) cümleler; bütün metin ya da sıradaki cümleler çevrilmez (uzun sürüyordu),
// daha fazlasını isteyen o yeri seçer. Vurgulu cümle kalmadıysa düğme seçmeyi söyler (`ask`).
function trTargets() {
  const chosen = trSelected().filter((p) => !trDone(p));
  if (trSelected().length) return { list: chosen.slice(0, TR_MAX), label: `Seçtiğiniz yerin Türkçesi (${Math.min(chosen.length, TR_MAX)} cümle)`, chosen: true };
  const open = trAll().filter((p) => !trDone(p));
  if (!open.length) return { list: [], label: "" };
  const marked = open.filter((p) => p.querySelector("mark"));
  if (marked.length) return { list: marked.slice(0, TR_MAX), label: marked.length === 1 ? "Vurgulu cümlenin Türkçesi" : `Vurgulu yerin Türkçesi (${Math.min(marked.length, TR_MAX)} cümle)` };
  return { list: [], label: "Çevirmek için bir yer seçin", ask: true };
}

function trLabel() {
  const button = $("tercume-dugme");
  if (!button || button.disabled) return;
  const t = trTargets();
  button.textContent = t.label || "Hepsi çevrildi";
  button.hidden = !t.list.length && !t.ask;
  button.classList.toggle("bekler", !!t.ask);
  button.setAttribute("aria-disabled", t.ask ? "true" : "false");
  const hide = $("tercume-gizle");
  if (hide) hide.hidden = !els.dbody.querySelector(".tercume");
}

function trPut(p, text, label) {         // cümlenin altına (âyet ve hadis satırlarının ardına) tercümesi
  if (trDone(p)) return;
  p.dataset.tr = "1";
  let after = p;
  while (after.nextElementSibling && after.nextElementSibling.classList.contains("meal")) after = after.nextElementSibling;
  const box = tx("div", "tercume");
  box.dir = "ltr";
  box.append(tx("span", "tercume-etiket", `${label || "Yapay zekâ tercümesi"}:`), document.createTextNode(" " + text));
  after.after(box);
  if (!els.dbody.querySelector(".tercume-not")) {
    els.dbody.append(tx("p", "small tercume-not", "Yapay zekâ tercümesidir, yayımlanmış bir tercüme değildir. Müellife ve mütercimlere mal edilmez."));
  }
}

function translationBar(published, ready) {
  if (!trAll().length && !published) return;
  const bar = tx("div", "tercume-cubuk");
  if (published) {
    const a = tx("button", "baglanti", `Yayımlanmış Türkçesi: ${published.ref}`);
    a.type = "button";
    a.addEventListener("click", () => openPublished(published));
    bar.append(a);
  }
  if (trAll().length) {
    const button = tx("button", "tercume-dugme", "Türkçesi");
    button.type = "button";
    button.id = "tercume-dugme";
    button.addEventListener("click", translateChosen);
    const hide = tx("button", "baglanti", "Türkçesini gizle");
    hide.type = "button";
    hide.id = "tercume-gizle";
    hide.addEventListener("click", hideTranslations);
    bar.append(button, hide);
    els.dbody.prepend(tx("p", "small metin-ipucu", "Çevirmek istediğiniz yeri seçip “Türkçesi”ne basın. Tercümeyi yapay zekâ yapar."));
  }
  els.dtools.prepend(bar);
  for (const p of trAll()) if (ready && p.dataset.id in ready) trPut(p, ready[p.dataset.id]);
  trLabel();
}

function hideTranslations() {            // Türkçe kapanır: bu paneldekiler kalkar, sonraki panellerde kendiliğinden gelmez
  setTrOn(false);
  for (const x of els.dbody.querySelectorAll(".tercume, .tercume-not")) x.remove();
  for (const p of trAll()) delete p.dataset.tr;
  trLabel();
}

document.addEventListener("selectionchange", () => { if (!els.sideText.hidden) trLabel(); });

async function translateChosen() {
  const button = $("tercume-dugme");
  const list = trTargets().list;
  if (!list.length) { trLabel(); return; }
  track("turkcesi");
  const lib = list[0].dataset.lib;
  const bar = button.closest(".tercume-cubuk");
  for (const x of bar.querySelectorAll(".hata, .kismi")) x.remove();
  button.disabled = true;
  button.textContent = "Çevriliyor…";
  try {
    const data = await api("tercume", { lib, ids: list.filter((p) => p.dataset.lib === lib).map((p) => p.dataset.id) });
    setTrOn(true);                       // bir kez çevirten okuyucuya Türkçe açık kalır
    const byId = Object.fromEntries((data.translations || []).map((x) => [x.id, x.text]));
    for (const p of trAll()) if (p.dataset.id in byId) trPut(p, byId[p.dataset.id], data.label);
    if (data.partial) bar.append(tx("p", "small kismi", "Seçilen yer uzun olduğu için ilk cümleleri çevrildi, devamı için düğmeye yeniden basın."));
    getSelection()?.removeAllRanges();
    const first = els.dbody.querySelector(`p.cumle[data-id="${CSS.escape(list[0].dataset.id)}"]`);
    first?.nextElementSibling?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  } catch (e) {
    const err = tx("p", "hata small", e.message);
    if (GUEST && /Hesap açarak/.test(e.message)) {
      const a = tx("a", "", " Hesap açın");
      a.href = `${P}kayit`;
      err.append(a);
    }
    bar.append(err);
  } finally {
    button.disabled = false;
    trLabel();
  }
}

async function openPublished(pub) {      // Risale'nin Arapça eserinin yayımlanmış Türkçesi (paralel bölümün başı)
  els.dpath.textContent = pub.ref;
  els.dsource.textContent = "";
  els.dbody.innerHTML = '<p class="small">Yükleniyor…</p>'; els.dtools.replaceChildren();
  els.sideText.scrollTop = 0;
  try {
    panelReload = () => openPublished(pub);
    const data = await api(`metin?id=${encodeURIComponent(pub.id)}${lgParam()}`);
    if (data.section_ref) els.dpath.textContent = data.section_ref;
    els.dbody.innerHTML = (data.sentences || []).map((s) => `<p class="cumle" dir="auto">${esc(s.text)}</p>`).join("")
      + '<p class="small">Bölümün başı gösterildi. Mütercimin tercümesidir.</p>';
    lugatBar(true, data.lugat);
  } catch (e) {
    els.dbody.innerHTML = `<p class="hata">${esc(e.message)}</p>`;
  }
}

// Tercümeden kopyalanan söz damgasıyla gider (yapay zekânın sözü müellifin ya da bir mütercimin sanılmasın)
let copyCounted = 0;                     // S26 (1): kopyalama, art arda olanlar bir kez
document.addEventListener("copy", () => {
  if (Date.now() - copyCounted > 5000) { copyCounted = Date.now(); track("kopyalama"); }
});
document.addEventListener("copy", (e) => {
  const sel = getSelection();
  if (!sel || sel.isCollapsed || !sel.rangeCount) return;
  const node = sel.getRangeAt(0).commonAncestorContainer;
  const inside = (node.nodeType === 1 ? node : node.parentElement)?.closest?.(".tercume, #metin-govde");
  if (!inside || !els.dbody.contains(inside) && inside !== els.dbody) return;
  const touches = [...els.dbody.querySelectorAll(".tercume")].some((x) => sel.containsNode(x, true));
  if (!touches) return;
  e.preventDefault();
  e.clipboardData.setData("text/plain", `${sel.toString()}\n\n(Türkçesi yapay zekâ tercümesidir, yayımlanmış bir tercüme değildir. Âyinedâr)`);
});

// ------------------------------------------------------------ lügat (S13.19.2)

// Kullanıcının kararları (2026-11-30): Kaynaklar panelindeki Risale metninde eski bir kelimeye dokununca risaleoku.com
// lügatındaki anlamı (cevaptaki alıntıya dokunmak kaynağı açmaya devam eder). Panelin metniyle birlikte sunucu, lügatta
// karşılığı olan kelime ve tamlamaları gönderir (`metin?lg=1`, `lugat.glossary`; okuma platformuyla aynı tablo); burada
// yalnız dokunulan kelimeyi kapsayan en uzun anahtar aranır. `lugatWords` Python'daki `normalize.search_words`'ün
// aynısıdır. "Lügat" anahtarı panelde, varsayılan açık (tarayıcıda `LG_KEY`). Arapça cümle ve tercüme girmez.
const LG_KEY = "sohbet:lugat";
let panelReload = null, panelGlossary = null;
function lgOn() { try { return localStorage.getItem(LG_KEY) !== "0"; } catch { return true; } }
function lgParam() { return lgOn() ? "&lg=1" : ""; }
const lugatWords = (t) => (t.replace(/I/g, "ı").replace(/İ/g, "i").toLowerCase().normalize("NFD").replace(/\p{M}/gu, "")
  .replace(/['’‘ʼ`]/g, "").replace(/ı/g, "i").replace(/ـ/g, "").match(/[\p{L}\p{N}_]+/gu) || []);

function lugatBar(turkish, glossary) {
  panelGlossary = glossary || null;
  if (!turkish || !els.dbody.querySelector("p.cumle:not([data-id])")) return;
  const bar = tx("div", "lugat-cubuk");
  const button = tx("button", "baglanti", lgOn() ? "Lügat: açık" : "Lügat: kapalı");
  button.type = "button";
  button.addEventListener("click", () => {
    try { localStorage.setItem(LG_KEY, lgOn() ? "0" : "1"); } catch { /* yok */ }
    lugatClose();
    if (panelReload) panelReload();
  });
  bar.append(button);
  els.dtools.append(bar);
  if (lgOn()) els.dbody.prepend(tx("p", "small metin-ipucu", "Eski bir kelimeye dokununca lügattaki anlamı çıkar."));
}

function caretAt(x, y) {
  if (document.caretPositionFromPoint) { const p = document.caretPositionFromPoint(x, y); return p && [p.offsetNode, p.offset]; }
  if (document.caretRangeFromPoint) { const r = document.caretRangeFromPoint(x, y); return r && [r.startContainer, r.startOffset]; }
  return null;
}

function lugatClose() {
  $("lugat")?.remove();
  for (const m of document.querySelectorAll("mark.lg")) m.replaceWith(...m.childNodes);
}

els.dbody.addEventListener("click", (e) => {
  if (e.target.closest("#lugat")) return;
  lugatClose();
  const g = panelGlossary;
  if (!g || !lgOn() || String(getSelection() || "").trim()) return;    // seçim yapılıyor (tercüme için)
  const host = e.target.closest("p.cumle:not([data-id]), .hasiye");
  if (!host || e.target.closest("a, button, .tercume, .meal")) return;
  const c = caretAt(e.clientX, e.clientY);
  if (!c || c[0].nodeType !== 3 || !host.contains(c[0])) return;
  const walker = document.createTreeWalker(host, NodeFilter.SHOW_TEXT);
  const nodes = []; let at = -1, n;
  while ((n = walker.nextNode())) { if (n === c[0]) at = nodes.reduce((s, x) => s + x.data.length, 0) + c[1]; nodes.push(n); }
  if (at < 0) return;
  const text = nodes.map((x) => x.data).join("");
  const toks = []; const re = /[\p{L}\p{M}\p{N}_'’‘ʼ`]+/gu; let m;
  while ((m = re.exec(text))) for (const w of lugatWords(m[0])) toks.push({ w, a: m.index, b: m.index + m[0].length,
    cut: /[.,;:!?()\[\]{}"“”«»…]/.test(text.slice(toks.length ? toks[toks.length - 1].b : 0, m.index)) });
  const i = toks.findIndex((t) => t.a <= at && at <= t.b);
  if (i < 0) return;
  // dokunulan kelimeyi kapsayan anahtarlar, en uzundan; noktalama tamlamayı keser
  const found = [];
  for (let len = 6; len >= 1; len--) for (let s0 = Math.max(0, i - len + 1); s0 <= i; s0++) {
    if (s0 + len > toks.length || toks.slice(s0 + 1, s0 + len).some((t) => t.cut)) continue;
    const k = toks.slice(s0, s0 + len).map((t) => t.w).join(" ");
    if (g.anahtar[k] && !found.some((f) => f.k === k)) found.push({ k, s0, len, hits: g.anahtar[k] });
  }
  if (!found.length) return;
  const box = tx("div", "");
  box.id = "lugat";
  const close = tx("button", "lugat-kapat", "×");
  close.type = "button";
  close.setAttribute("aria-label", "Kapat");
  close.addEventListener("click", lugatClose);
  box.append(close);
  const seen = new Set();
  let rows = 0;
  for (const f of found) for (const [id, how] of f.hits) {
    if (seen.has(id) || !g.madde[id]) continue;
    seen.add(id);
    if (++rows > 6) continue;
    const [word, meaning] = g.madde[id];
    const head = tx("div", "lugat-madde", word);
    if (how === "stem") head.append(tx("span", "small", ` (metinde «${text.slice(toks[f.s0].a, toks[f.s0 + f.len - 1].b)}»)`));
    box.append(head, tx("div", "lugat-anlam", meaning));
  }
  if (!rows) return;
  box.append(tx("div", "lugat-kaynak", `${(g.kaynak && g.kaynak.ad) || "risaleoku.com lügatı"} · nâşirin lügatıdır, metnin parçası değildir`
    + (rows > 6 ? ` · ${rows - 6} madde daha` : "")));
  // en uzun eşleşme metinde işaretlenir
  const best = found[0], from = toks[best.s0].a, to = toks[best.s0 + best.len - 1].b;
  let pos = 0;
  for (const x of nodes) {
    const a = Math.max(from, pos), b = Math.min(to, pos + x.data.length);
    if (a < b) {
      const mid = a > pos ? x.splitText(a - pos) : x;
      if (b - a < mid.data.length) mid.splitText(b - a);
      const mk = document.createElement("mark"); mk.className = "lg";
      mid.parentNode.insertBefore(mk, mid); mk.appendChild(mid);
    }
    pos += x.data.length;
  }
  document.body.append(box);
  const r = (document.querySelector("mark.lg") || host).getBoundingClientRect();
  const w = box.offsetWidth;
  box.style.left = `${Math.min(Math.max(8, r.left), document.documentElement.clientWidth - w - 8)}px`;
  const below = r.bottom + 6, h = box.offsetHeight;
  box.style.top = `${below + h > innerHeight - 8 && r.top - h - 6 > 8 ? r.top - h - 6 : below}px`;
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") lugatClose(); });
els.sideText.addEventListener("scroll", lugatClose, { passive: true });
document.addEventListener("click", (e) => { if (!e.target.closest("#lugat, #metin-govde")) lugatClose(); });

// ------------------------------------------------------------ soru

// S26 (1): cevap yazılırken sayfa kapanırsa sayılır (cevap sunucuda yine biter, B13)
window.addEventListener("pagehide", () => { if (busy) track("yarida-kapatma"); });

function setBusy(on) {
  busy = on;
  els.send.disabled = on;
  els.fresh.disabled = on;
}

// B13: cevap sunucuda sayfadan bağımsız sürer. Bağlantı koparsa sayfa kaldığı olaydan yeniden bağlanır
// (`api/sor/devam?from=N`); sayfa kapanıp yeniden açılınca süren ya da bitip ulaşmamış cevabı alır (`resumePending`).
// `resume`: sunucunun `job` bilgisi (soru, kip, kütüphaneler); verilirse soru yeniden gönderilmez.
async function ask(question, resume = null) {
  if (busy || !question.trim()) return;
  hideTourNotice();                      // S13.23.7: soru sorulunca bildirim bu açılışta kalkar
  setBusy(true);
  els.empty.hidden = true;
  const owner = cur;                     // cevap bu konuşmaya yazılır
  const turn = resume ? { q: question.trim(), mode: resume.mode || "serbest", libraries: resume.libraries || [] }
    : { q: question.trim(), mode: state.mode, libraries: kipOf(state.mode).risale_only ? [] : [...state.libraries],
        risale_off: risaleClosed() || undefined };
  const requested = turn.mode;           // S15.3: sorulan kip (Otomatik ise sunucu çözer, `done.mode`)
  const box = renderTurn(turn);
  els.list.append(box);
  const answer = box.querySelector(".cevap");
  const status = el("div", "durum", resume ? "Cevap alınıyor…" : "Soru gönderiliyor…");
  const steps = [];                      // biten araç adımları
  let current = null;                    // şu anki satır (araç adımıysa biter bitmez listeye geçer)
  let trail = stepList(steps);
  box.insertBefore(trail, answer);
  box.insertBefore(status, answer);
  const showSteps = () => { const fresh = stepList(steps); trail.replaceWith(fresh); trail = fresh; };
  box.scrollIntoView({ block: "start", behavior: "smooth" });

  let draft = "";
  let frame = 0;
  const verses = {};                     // S23.3: akışta gelen âyet blokları (işaret -> Markdown)
  // S23.4: geçici kaynaklar (sunucunun `source` olayları, geçici numarasıyla); `done` gelince kesinleşir
  const prov = [];
  const provMarks = {};                  // işaret -> geçici numara
  let provBox = null, provDirty = false;
  const showProvisional = () => {
    provDirty = false;
    numberSources([...owner.turns, { sources: prov }]);
    const wrap = el("div", "kaynaklar gecici");
    wrap.append(el("h4", "", "Kaynaklar"));
    wrap.append(el("p", "kaynak-adi", "Cevap bitince denetlenip kesinleşir."));
    wrap.append(sourceList(turnPieces(prov)));
    if (provBox) provBox.replaceWith(wrap); else answer.after(wrap);
    provBox = wrap;
    renderSide();
  };
  const dropProvisional = () => {
    prov.length = 0;
    for (const k of Object.keys(provMarks)) delete provMarks[k];
    for (const k of Object.keys(verses)) delete verses[k];
    if (provBox) { provBox.remove(); provBox = null; }
    if (owner === cur) { numberSources(); renderSide(); }
  };
  // Akışta yalnız değişen düğümler yenilenir (morph): bütün cevabı her karede yeniden yazmak alıntıların üzerindeki
  // fare rengini açıp kapatıyordu ve seçimi bozuyordu.
  const paint = () => {
    frame = 0;
    const t = document.createElement("template");
    let text = withVerses(draft, verses), refs = null;
    if (prov.length && owner === cur) {
      if (provDirty) showProvisional();
      text = text.replace(/\[\[\s*([^\[\]\s]+?)\s*\]\]/g, (m, id) => (provMarks[id] ? `[${provMarks[id]}]` : m));
      refs = new Map(prov.map((s) => [s.n, s]));
    }
    t.innerHTML = markdown(text, refs);
    morph(answer, t.content);
  };
  // saklanan konuşmanın geçmişini sunucu okur; geçici konuşmada tarayıcı gönderir
  const body = owner.id ? { question: turn.q, conversation: owner.id }
    : state.keep ? { question: turn.q } : { question: turn.q, history: owner.turns.map((t) => ({ q: t.q, a: t.a, r: t.r })) };
  body.mode = turn.mode;
  body.libraries = turn.libraries;
  if (state.models.length) body.model = turn.model || state.model;       // D17.6: yalnız izinli hesapta
  if (state.base === RISALE_ONLY && turn.mode !== RISALE_ONLY) body.risale = true;    // S15.3
  if (!resume && turn.risale_off) body.risale_off = true;                              // B15.6
  if (!resume && state.closedGroups.length && turn.libraries.includes("klasik")) body.closed_groups = [...state.closedGroups];   // B15.7
  let finished = false;

  const handle = (event, data) => {
    if (event === "status") {
      if (current && current.step) { steps.push(current.text); showSteps(); }
      current = data;
      status.textContent = data.text; status.hidden = false;
    }
    else if (event === "done" && Array.isArray(data.libraries)) {
      // S13.23.3: kipin ya da konuşmanın açtığı kütüphane yalnız bu konuşmada açıktır; okuyucunun seçimi (Ayarlar)
      // değişmez. Tur konuşmaya eklenince işaret onu da gösterir.
      turn.libraries = data.libraries;
      turn.risale_off = !!data.risale_off;
    }
    if (event === "delta") {
      draft += data.text;
      status.hidden = true;
      if (!frame) frame = requestAnimationFrame(paint);
    } else if (event === "verse") {
      verses[data.id] = data.markdown;
      if (!frame) frame = requestAnimationFrame(paint);
    } else if (event === "source") {
      provMarks[data.mark] = data.n;
      if (!prov.some((s) => s.n === data.n)) { prov.push(data); provDirty = true; }
      if (!frame) frame = requestAnimationFrame(paint);
    } else if (event === "clear") { draft = ""; answer.innerHTML = ""; dropProvisional(); }
    else if (event === "restart") {
      draft = ""; answer.innerHTML = ""; dropProvisional();
      status.textContent = data.text; status.hidden = false;
    } else if (event === "done") {
      finished = true;
      Object.assign(turn, { markdown: data.markdown, sources: data.sources, corrected: data.corrected,
        steps: data.steps || [], lang: data.lang });
      if (data.model) Object.assign(turn, { model: data.model, seconds: data.seconds, cost: data.usage && data.usage.cost });
      if (data.mode) turn.mode = data.mode;            // S15.3: Otomatik'in seçtiği kip
      if (data.auto) turn.auto = true;
      if (data.conversation) {
        turn.n = data.n;
        if (!owner.id) {
          owner.id = data.conversation;
          owner.title = owner.title || turn.q.replace(/\s+/g, " ").slice(0, 80);
        }
      } else {
        turn.a = data.raw;               // geçici konuşma: sonraki soruda geçmiş olarak gider
        turn.r = data.reads;             // ve çağrılan araçlar (S13.4 (c))
        turn.seal = data.seal; turn.sig = data.sig;    // S13.19.1: sunucunun imzası (paylaşırken olduğu gibi geri gider)
      }
      owner.turns.push(turn);
      // S13.13: tarama bir sorunun kipidir; S15.3: seçilen kip tek soru sürer, sonra okuyucunun kalıcı seçimine
      // (Otomatik ya da "Risale-i Nur'dan") dönülür
      if (requested !== state.base && state.mode === requested) { state.mode = state.base; renderModes(); }
      renderLibraries();
      if (typeof data.remaining === "number") { state.remaining = data.remaining; state.questions = data.questions; }
      renderQuota();
      if (owner !== cur) return;          // başka konuşma açıldıysa sayfaya çizilmez (busy iken açılamaz)
      saveLocal();
      numberSources();
      const fresh = renderTurn(turn);
      fresh._index = owner.turns.length - 1;
      replaceKeepingView(box, fresh);
      renderSide();
      if (owner.id) { setHash(owner.id); refreshHistory(); }
      renderTitle();
    } else if (event === "error") {
      finished = true;
      dropProvisional();
      status.remove();
      box.append(el("p", "hata", esc(data.message)));
    }
  };

  let received = 0;                      // sunucudan alınan olay sayısı: yeniden bağlanınca oradan sürer
  const read = async (r) => {            // akışı okur; bağlantı koparsa hata atar
    const reader = r.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    for (;;) {
      const { value, done } = await reader.read();
      if (done) return;
      buf += dec.decode(value, { stream: true });
      let k;
      while ((k = buf.indexOf("\n\n")) >= 0) {
        const chunk = buf.slice(0, k); buf = buf.slice(k + 2);
        let event = "message", data = "";
        for (const l of chunk.split("\n")) {
          if (l.startsWith("event: ")) event = l.slice(7);
          else if (l.startsWith("data: ")) data += l.slice(6);
        }
        received += 1;
        try { handle(event, JSON.parse(data || "{}")); } catch { /* bozuk parça */ }
      }
    }
  };
  const lost = "Cevap yarıda kaldı ve alınamadı. Hakkınız düşmedi, soruyu yeniden sorabilirsiniz.";

  try {
    if (!resume) {
      const r = await fetch(`${P}api/sor`, {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (r.status === 401) { location.href = `${P}giris?next=${encodeURIComponent(P)}`; return; }
      if (!r.ok || !r.body) {
        let msg = "Soru gönderilemedi.", signup = false;
        try { const d = await r.json(); msg = d.error || msg; signup = !!d.signup; } catch { /* yok */ }
        if (signup) renderGuest(msg);                // S17.2: hesap açmaya çağrı
        handle("error", { message: msg });
        return;
      }
      try { await read(r); } catch { /* bağlantı koptu: aşağıda yeniden bağlanılır */ }
    }
    // cevap bitmeden akış kesildiyse (ya da sayfa yeniden açıldıysa) sunucudaki işe yeniden bağlan
    for (let attempt = 0; !finished && attempt < 6; attempt++) {
      if (attempt || !resume) {
        status.textContent = "Bağlantı koptu, cevap yeniden alınıyor…"; status.hidden = false;
        await new Promise((ok) => setTimeout(ok, 1000 * 2 ** Math.min(attempt, 4)));
      }
      let r;
      try { r = await fetch(`${P}api/sor/devam?from=${received}`, { credentials: "same-origin" }); }
      catch { continue; }                // ağ yok: biraz sonra yeniden
      if (r.status === 401) { location.href = `${P}giris?next=${encodeURIComponent(P)}`; return; }
      if (r.status === 204) break;       // sunucuda iş yok: servis yeniden başlamış
      if (!r.ok || !r.body) continue;
      try { await read(r); } catch { /* yine koptu */ }
    }
    if (!finished) handle("error", { message: lost });
  } catch {
    if (!finished) handle("error", { message: lost });
  } finally {
    setBusy(false);
    focusInput();
  }
}

// B13: sayfa açılınca sunucuda süren ya da bitip bu sayfaya ulaşmamış cevap varsa onu göster
async function resumePending() {
  let meta;
  try {
    const r = await fetch(`${P}api/sor/devam?peek=1`, { credentials: "same-origin" });
    if (r.status !== 200) return;
    meta = await r.json();
  } catch { return; }
  if (meta.conversation && meta.finished) {
    // cevap konuşmaya yazıldı: konuşmayı aç, işi kapat (sunucu bellekten siler)
    if (!cur || cur.id !== meta.conversation) await openConversation(meta.conversation, { push: true });
    fetch(`${P}api/sor/devam?from=${meta.events}`, { credentials: "same-origin" }).catch(() => {});
    return;
  }
  if (meta.conversation && (!cur || cur.id !== meta.conversation)) await openConversation(meta.conversation, { push: true });
  else if (cur && cur.id && !meta.conversation) newConversation();
  await ask(meta.question, meta);
}

els.form.addEventListener("submit", (ev) => {
  ev.preventDefault();
  const q = els.input.value;
  if (!q.trim() || busy) return;
  els.input.value = "";
  grow();
  if (cur.example) newConversation();                   // örnek konuşmaya soru eklenmez
  ask(q);
});
els.input.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && !ev.shiftKey && !ev.isComposing) { ev.preventDefault(); els.form.requestSubmit(); }
});
function grow() { els.input.style.height = "auto"; els.input.style.height = els.input.scrollHeight + "px"; }
els.input.addEventListener("input", grow);
$("ornekler").addEventListener("click", (ev) => {
  const b = ev.target.closest(".ornek");
  if (b) { track("ornek-soru"); state.mode = b.dataset.mode || state.base; renderModes(); ask(b.dataset.q); }
});
$("baska-ornek").addEventListener("click", renderExamples);
els.fresh.addEventListener("click", newConversation);

// ------------------------------------------------------------ örnek konuşma ve rehber (S13.23.6)

// Kullanıcının kararı (2026-11-27): ilk girişte kısa bir tanıtım; önceden hazırlanmış bir soru ve cevap üzerinde
// kaynağa dokunup metni okumayı gösterir. Cevap sistemin gerçek cevabıdır (`sohbet ornek`), kısaltılmaz ve düzeltilmez;
// konuşma listesinin başında hep durur, salt okunurdur (soru sorulunca yeni konuşma açılır, geri bildirim yok).
// Rehber kendiliğinden açılmaz (S13.23.7, kullanıcının kararı 2026-11-28): ilk girişte sağ üstte "Nasıl kullanacağınızı
// öğrenin" bildirimi çıkar, rehber "Başlayın" ile başlar. Rehber bitince ya da bildirim kapatılınca görüldüğü hesapta
// tutulur; bildirime dokunmadan soru sorulursa yalnız bu açılışta gizlenir, sonraki girişte yine çıkar.
// Ayarlar › Belgeler'den ve `#tanitim` ile rehber doğrudan açılır.
// S14.5: genel sayfanın örneği "Kişi imanını nasıl arttırır?" sorusuna bütün kütüphanelerle verilen gerçek cevap
const EXAMPLE_TITLE = GENEL ? "Kişi imanını nasıl arttırır?" : "İmanımı nasıl arttırabilirim?";
const EXAMPLE_FILE = GENEL ? "ornek-konusma-genel.json" : "ornek-konusma.json";
let exampleData = null;
async function openExample({ push = true } = {}) {
  if (busy) return;
  if (!docked.left.matches) closeDrawers();
  try {
    if (!exampleData) {
      const r = await fetch(`${P}static/${EXAMPLE_FILE}?v=${document.body.dataset.v}`, { credentials: "same-origin" });
      exampleData = await r.json();
    }
  } catch { return; }
  cur = { id: null, example: true, title: "Örnek konuşma", turns: exampleData.turns.map((x) => ({ ...x, example: true })) };
  if (push && location.hash !== "#ornek") history.pushState(null, "", "#ornek");
  showList();
  renderAll();
  els.list.firstElementChild?.scrollIntoView({ block: "start" });
}

const TOUR = [
  { target: () => els.list.querySelector(".cevap blockquote"), title: "Örnek bir konuşma",
    text: GENEL ? "Bu, sayfanın gerçek bir cevabı. Cevaplar kaynaklardan alıntılarla gelir, alıntılar eserdeki sözleriyle, olduğu gibi verilir."
      : "Bu, sayfanın gerçek bir cevabı. Cevaplar Risale-i Nur'dan alıntılarla gelir, alıntılar eserdeki sözleriyle, olduğu gibi verilir." },
  { target: () => els.list.querySelector(".cevap .ref"), title: "Her alıntının bir numarası var",
    text: "Alıntının ardındaki numara, onun eserdeki yeridir. Numaraya ya da alıntıya dokununca o yer açılır.",
    after: () => els.list.querySelector(".cevap .ref")?.click() },
  { target: () => els.side, title: "Metni bağlamıyla okuyun",
    text: "Kaynaklar panelinde alıntının geçtiği bölüm açılır: üstte eserdeki yeri, alıntılanan cümleler koyu yazılı. Önünü ve ardını buradan okuyabilirsiniz. Eski bir kelimeye dokununca lügattaki anlamı çıkar." },
  // S21: Arapça kaynağın Türkçesi (kullanıcının kararı, 2026-11-30: rehbere girsin)
  { target: () => els.side, title: "Arapça metnin Türkçesi",
    text: "Kaynak Arapçaysa (tefsirler, hadis kitapları, klasik eserler) panelin üstünde “Türkçesi” düğmesi çıkar. Metinden bir yer seçerseniz yalnız orası çevrilir. Bir kez çevirtince Türkçe açık kalır, “Türkçesini gizle” ile kapanır. Tercümeyi yapay zekâ yapar, yayımlanmış bir tercüme değildir, her cümlenin altında öyle yazılıdır.",
    after: () => { showList(); if (!docked.right.matches) closeDrawers(); } },
  { target: () => $("kip-dugme"), title: "Mod",
    text: GENEL ? "Mod kendiliğinden seçilir: âyet sorusu âyet çalışmasıyla, hadis sorusu hadis çalışmasıyla, “nerelerde geçer” sorusu konu taramasıyla cevaplanır. İsterseniz buradan kendiniz seçersiniz. “Risale-i Nur'dan” seçilirse cevaplar siz kapatana kadar yalnız Risale-i Nur'dan gelir."
      : "Mod kendiliğinden seçilir: âyet sorusu âyet çalışmasıyla, hadis sorusu hadis çalışmasıyla, “nerelerde geçer” sorusu konu taramasıyla cevaplanır. İsterseniz buradan kendiniz seçersiniz." },
  { target: () => ($("kutuphaneler").hidden ? els.settingsOpen : $("kutuphaneler")), title: "Kütüphaneler ve ayarlar",
    text: GENEL ? "Cevaplar açık kütüphanelerden gelir: önce Kur'ân ve hadis, sonra açıklayanlar. Kütüphaneleri, temayı ve yazı boyutunu Ayarlar'dan değiştirirsiniz. Örnek konuşma solda durur, bu rehberi Ayarlar › Belgeler'den yeniden açabilirsiniz."
      : "Cevaplar her zaman Risale-i Nur'a dayanır. Tefsir, Hadis ve Klasik eserleri, temayı ve yazı boyutunu Ayarlar'dan değiştirirsiniz. Örnek konuşma solda durur, bu rehberi Ayarlar › Belgeler'den yeniden açabilirsiniz." },
];
let tourAt = -1;
const tourBox = $("rehber"), tourLight = $("rehber-isik"), tourShade = $("rehber-perde");
async function startTour() {
  if (busy) return;
  hideTourNotice();
  await openExample({ push: location.hash !== "#ornek" });
  if (!cur.example) return;
  tourAt = 0;
  showTourStep();
}
function markTourSeen() {
  if (state.tourSeen) return;
  state.tourSeen = true;
  if (GUEST) { try { localStorage.setItem(GUEST_TOUR, "1"); } catch { /* yok */ } return; }
  api("ayarlar", { tour_seen: true }).catch(() => {});
}
function endTour({ fresh = false } = {}) {
  tourAt = -1;
  tourBox.hidden = tourLight.hidden = tourShade.hidden = true;
  markTourSeen();
  if (location.hash === "#tanitim") history.replaceState(null, "", "#ornek");
  if (fresh) newConversation();
}
function showTourStep() {
  const step = TOUR[tourAt];
  const target = step && step.target();
  if (!target) { endTour(); return; }
  target.scrollIntoView({ block: "center", behavior: "instant" });
  $("rehber-sayi").textContent = `${tourAt + 1} / ${TOUR.length}`;
  $("rehber-baslik").textContent = step.title;
  $("rehber-yazi").textContent = step.text;
  const last = tourAt === TOUR.length - 1;
  $("rehber-ileri").textContent = last ? "Kendi sorumu soracağım" : "İleri";
  $("rehber-gec").hidden = last;
  tourBox.hidden = tourLight.hidden = tourShade.hidden = false;
  placeTour();
  setTimeout(placeTour, 350);                    // panel ve çekmece animasyonu bitince yeniden ölç
  $("rehber-ileri").focus({ preventScroll: true });
}
function placeTour() {
  if (tourAt < 0) return;
  const target = TOUR[tourAt].target();
  if (!target) return;
  const r = target.getBoundingClientRect(), pad = 6;
  Object.assign(tourLight.style, { left: `${r.left - pad}px`, top: `${r.top - pad}px`,
    width: `${r.width + 2 * pad}px`, height: `${r.height + 2 * pad}px` });
  // perde hedefin çevresini karartır: dört dikdörtgen (üst, alt, sol, sağ); hedef açık kalır, tıklamayı perde tutar
  const x0 = Math.max(0, r.left - pad), y0 = Math.max(0, r.top - pad);
  const x1 = Math.min(innerWidth, r.right + pad), y1 = Math.min(innerHeight, r.bottom + pad);
  const [above, below, before, after] = tourShade.children;
  const put = (e, x, y, w, h) => Object.assign(e.style, { left: `${x}px`, top: `${y}px`,
    width: `${Math.max(0, w)}px`, height: `${Math.max(0, h)}px` });
  put(above, 0, 0, innerWidth, y0);
  put(below, 0, y1, innerWidth, innerHeight - y1);
  put(before, 0, y0, x0, y1 - y0);
  put(after, x1, y0, innerWidth - x1, y1 - y0);
  const box = tourBox.getBoundingClientRect(), vw = innerWidth, vh = innerHeight, gap = 12;
  let top = r.bottom + pad + gap;
  if (top + box.height > vh - 8) top = r.top - pad - gap - box.height;          // altta yer yoksa üstte
  if (top < 8) top = Math.max(8, Math.min(vh - box.height - 8, r.top + 16));      // ikisi de yoksa hedefin üstüne
  const left = Math.max(8, Math.min(vw - box.width - 8, r.left + r.width / 2 - box.width / 2));
  Object.assign(tourBox.style, { left: `${left}px`, top: `${top}px` });
}
$("rehber-ileri").addEventListener("click", async () => {
  const step = TOUR[tourAt];
  if (tourAt === TOUR.length - 1) { endTour({ fresh: true }); return; }
  if (step && step.after) { step.after(); await new Promise((ok) => setTimeout(ok, 450)); }   // metin ve çekmece açılsın
  tourAt += 1;
  showTourStep();
});
$("rehber-gec").addEventListener("click", () => endTour());
addEventListener("resize", placeTour);
document.addEventListener("scroll", placeTour, true);
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape" && tourAt >= 0) endTour(); });
$("rehber-yeniden").addEventListener("click", () => { els.settings.close(); startTour(); });

const tourNotice = $("rehber-bildirim");
// Hesapsız okuyucuda bildirim şeridin altına iner: şeridin düğmelerini örtmesin (2026-11-29, kullanıcının kararı:
// arama motorundan ilk kez gelen okuyucu rehbere en çok muhtaç olandır).
function showTourNotice() {
  if (tourAt >= 0) return;
  const strip = $("misafir");
  tourNotice.style.top = strip && !strip.hidden ? `${Math.round(strip.getBoundingClientRect().bottom) + 8}px` : "";
  tourNotice.hidden = false;
}
function hideTourNotice() { tourNotice.hidden = true; }
function dismissTourNotice() { hideTourNotice(); markTourSeen(); }
$("rehber-bildirim-basla").addEventListener("click", () => startTour());
$("rehber-bildirim-kapat").addEventListener("click", dismissTourNotice);
$("rehber-bildirim-sonra").addEventListener("click", dismissTourNotice);

// ------------------------------------------------------------ model seçimi (D17.6), S23.2'den beri düşünme seçimi
// (seçenekler sunucudan: varsayılan model, `+ilk`, `+kapali`; bu kod değişmedi)

// Yalnız izinli hesapta (`SOHBET_MODEL_SECEN`): sunucu `durum`da seçilebilen modelleri verir; seçim tarayıcıda
// hatırlanır, her soruyla gider, cevabın altına model, süre ve yaklaşık maliyet yazılır.
const MODEL_KEY = "sohbet_model";

function modelLine(turn) {
  const m = state.models.find((x) => x.id === turn.model);
  const parts = [m ? m.label : turn.model];
  if (typeof turn.seconds === "number") parts.push(`${Math.round(turn.seconds)} sn`);
  if (typeof turn.cost === "number") parts.push(`${turn.cost.toFixed(4).replace(".", ",")} $`);
  return parts.join(" · ");
}

function renderModelChoice() {
  const sel = $("model-sec");
  if (!state.models.length) { sel.hidden = true; return; }
  sel.innerHTML = state.models.map((m) => `<option value="${esc(m.id)}">${esc(m.label)}</option>`).join("");
  sel.value = state.model;
  sel.hidden = false;
  sel.onchange = () => {
    state.model = sel.value;
    try { localStorage.setItem(MODEL_KEY, state.model); } catch { /* yalnız bu sayfada */ }
  };
}

// ------------------------------------------------------------ açılış

async function start() {
  layout();
  renderWelcome();
  renderExamples();
  renderModes();
  renderLibraries();
  try {
    const s = await api("durum");
    Object.assign(state, { keep: s.keep, questions: s.questions, remaining: s.remaining, tourSeen: s.tour !== false });
    if (Array.isArray(s.models) && s.models.length) {
      let saved = null;
      try { saved = localStorage.getItem(MODEL_KEY); } catch { /* yok */ }
      state.models = s.models;
      state.model = s.models.some((m) => m.id === saved) ? saved : s.model;
      renderModelChoice();
    }
    if (s.guest) {
      try { state.tourSeen = localStorage.getItem(GUEST_TOUR) === "1"; } catch { state.tourSeen = true; }
    }
  } catch { /* varsayılanlarla sürer */ }
  if (GUEST) prepareGuestSettings();
  renderQuota();
  await refreshHistory();
  const m = location.hash.match(/^#k\/([\w-]+)$/);
  if (m) await openConversation(m[1], { push: false });
  else if (location.hash === "#ornek") await openExample({ push: false });
  else {
    cur = { id: null, title: "", turns: state.keep ? [] : loadLocal() };
    renderAll();
  }
  await resumePending();
  if (busy) return;
  if (arrival && !els.input.value) {            // S24 (3): dolu açılan soru kutusu, gönderilmez
    els.input.value = arrival; grow(); els.input.focus();
    return;
  }
  if (location.hash === "#tanitim") startTour();
  else if (!state.tourSeen) setTimeout(() => { if (!busy) showTourNotice(); }, 700);   // sayfa yerleşsin, sonra gelsin
}

// S13.15.4 (3): PWA. Servis çalışanı yalnız bağlantı yokken "çevrimdışısınız" sayfasını gösterir (önbellek yok).
// Ayarlar › Görünüm'de ana ekrana ekleme: Android/Chrome'da tarayıcının ekleme penceresi, iPhone'da Safari'nin yolu.
if ("serviceWorker" in navigator) navigator.serviceWorker.register(`${P}sw.js`, { scope: P }).catch(() => {});
{
  const box = $("uygulama"), note = $("uygulama-yazi"), btn = $("uygulama-ekle");
  const standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  let prompt = null;
  if (standalone) box.hidden = true;
  else if (ios) note.textContent = "Sohbeti ana ekranınıza ekleyip bir uygulama gibi açabilirsiniz: Safari'de alttaki "
    + "Paylaş düğmesine (kare ve yukarı ok), sonra \u201cAna Ekrana Ekle\u201dye dokunun.";
  else note.textContent = "Sohbeti ana ekranınıza ya da bilgisayarınıza uygulama olarak ekleyebilirsiniz: tarayıcının "
    + "menüsünden \u201cAna ekrana ekle\u201d ya da \u201cUygulamayı yükle\u201dyi seçin.";
  addEventListener("beforeinstallprompt", e => { e.preventDefault(); prompt = e; btn.hidden = false; });
  addEventListener("appinstalled", () => { box.hidden = true; });
  btn.addEventListener("click", async () => {
    if (!prompt) return;
    prompt.prompt();
    await prompt.userChoice.catch(() => null);
    prompt = null; btn.hidden = true;
  });
}

// S24 (3): geliş işareti (`?k=ig|wa|paylasim`, kişisiz sayılır, S26) ve dolu soru kutusu (`?q=…` ya da paylaşılan
// sayfanın kutusundan sessionStorage; soru gönderilmez, okuyucu "Sor"a basar). İkisi de adresten hemen silinir.
const ARRIVALS = ["ig", "wa", "paylasim"], PREFILL = "sohbet-dolu-soru", PREFILL_MAX = 500;
function readArrival() {
  const q = new URLSearchParams(location.search);
  if (ARRIVALS.includes(q.get("k"))) track(`gelis-${q.get("k")}`);
  let text = (q.get("q") || "").trim().slice(0, PREFILL_MAX);
  try {
    const kept = sessionStorage.getItem(PREFILL);
    if (kept) { text = text || kept; sessionStorage.removeItem(PREFILL); }
  } catch { /* yok */ }
  if (q.has("k") || q.has("q")) {
    q.delete("k"); q.delete("q");
    const rest = q.toString();
    history.replaceState(null, "", location.pathname + (rest ? `?${rest}` : "") + location.hash);
  }
  return text;
}

// S24 (4): Instagram, Facebook gibi uygulamaların kendi içindeki tarayıcı. Google orada girişe izin vermez, ana
// ekrana eklenemez: şerit tarayıcıda açmanın yolunu söyler (Android'de Chrome'a geçiren bağlantı, iPhone'da menü).
// Kapatılırsa o sekmede yeniden çıkmaz. Giriş sayfası aynı notu sunucuda yazar (`sohbet_hesap.in_app`).
const IN_APP = /Instagram|FBAN|FBAV|FB_IAB|FBIOS|Snapchat|TikTok|musical_ly|BytedanceWebview|\bLine\/|Twitter/i;
function inAppBanner() {
  const ua = navigator.userAgent;
  if (!IN_APP.test(ua)) return;
  try { if (sessionStorage.getItem("uygulama-ici-kapali")) return; } catch { /* yok */ }
  track("uygulama-ici");
  const where = /Instagram/i.test(ua) ? "Instagram'ın" : /FBAN|FBAV|FB_IAB|FBIOS/.test(ua) ? "Facebook'un"
    : "bir uygulamanın";
  const android = /Android/i.test(ua);
  $("uygulama-ici-yazi").textContent = `Bu sayfa ${where} içinde açıldı. Google ile giriş ve ana ekrana ekleme burada `
    + (android ? "çalışmayabilir. Sayfayı tarayıcıda açabilirsiniz." : "çalışmayabilir. Sağ üstteki \u22ef menüsünden "
    + "\u201cTarayıcıda aç\u201d ya da \u201cSafari'de aç\u201d deyin.");
  const open = $("uygulama-ici-ac");
  if (android) {
    const here = location.href.replace(/^https?:\/\//, "");
    open.href = `intent://${here}#Intent;scheme=https;package=com.android.chrome;`
      + `S.browser_fallback_url=${encodeURIComponent(location.href)};end`;
    open.hidden = false;
    open.addEventListener("click", () => track("tarayicida-ac"));
  }
  $("uygulama-ici-kapat").addEventListener("click", () => {
    $("uygulama-ici").hidden = true;
    try { sessionStorage.setItem("uygulama-ici-kapali", "1"); } catch { /* yok */ }
  });
  $("uygulama-ici").hidden = false;
}

const arrival = readArrival();
inAppBanner();
if (SHARED) startShared(); else start();
