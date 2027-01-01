// S12.3: sohbet sayfası. Cevap Server-Sent Events ile akar.
// S13.20: sayfa iki dillidir (`<html lang>`): okuyucuya giden her metin `L("Türkçe", "English")`, istekler `X-Dil`
// başlığını taşır; kategori anahtarları Türkçe kalır (ayrıntı `dil.py` başında).
// S12.11: kaynaklara ya da alıntıya dokununca metin Kaynaklar panelinde bağlamıyla açılır, cevap yanında kalır.
// S13.1: solda konuşmalar (geçmiş, "Yeni konuşma", en altta ayarlar), sağda Kaynaklar; ikisi de açılıp kapanır, dar
// ekranda çekmecedir. Konuşmalar hesapta saklanır (ayar açıksa; sunucu geçmişi kendisi okur). Ayar kapalıyken konuşma
// S12'deki gibi yalnız bu tarayıcıda (localStorage) durur ve her soruda önceki sorular ve cevaplar yeniden gönderilir.
// Açık konuşmanın kimliği adreste (#k/<kimlik>): sayfa yenilenince ve geri tuşunda aynı konuşma açılır.
// S13.2: panellerin genişliği aradaki çizgiyi sürükleyerek (ya da odaklanıp ok tuşlarıyla) ayarlanır; ayarlar
// sekmelidir (Hesap, Konuşmalar, Kütüphaneler, Görünüm, Belgeler); görünüm (tema, cevapların yazı boyutu) ve genişlikler bu cihazda.
// S13.3: yeni konuşmada örnek sorular sayfanın yeteneklerinden seçilir; cevap beklenirken yapılan adımlar ("… okunuyor")
// dizilir, cevabın üstünde açılır bir özet olarak kalır.
// S34: mod yok; soru kutusundaki kütüphane düğmesi kapsamı seçer (Bütün kütüphaneler, Yalnız Risale-i Nur, Kendim
// seçeyim: Ayarlar › Kütüphaneler). Konuşmada açılmış kütüphane o konuşmada açık kalır.
"use strict";
// S13.20: sayfanın dili (sunucu `<html lang>`'ı adresten ya da çerezden kurar; dil.py). Metinler iki dilde yan yana:
// L("Türkçe", "English"). İstekler dili `X-Dil` başlığıyla taşır (sunucunun iletileri ve tercümenin dili).
const EN = document.documentElement.lang === "en";
const L = (tr, en) => (EN ? en : tr);
const LOCALE = EN ? "en-US" : "tr-TR";
const num0 = (n) => Number(n).toLocaleString(LOCALE);
const DIL = { "X-Dil": EN ? "en" : "tr" };

const P = document.body.dataset.prefix;
const KEY = "sohbet:konusma";          // geçici konuşma (saklama kapalıyken)
const PANELS = "sohbet:paneller";      // geniş ekranda panellerin açık/kapalı tercihi
const WIDTHS = "sohbet:genislik";      // geniş ekranda panellerin genişliği
const LOOK = "sohbet:gorunum";         // tema ve yazı boyutu
const $ = (id) => document.getElementById(id);

// Safari 15.4'ten eski sürümler <dialog>'u bilmez (bir okuyucunun Mac'inde Ayarlar penceresi sayfanın altında açık
// duruyordu): showModal, close ve open burada kurulur, pencereyi CSS'teki `.dlg-yedek` ortalar, perde ardında durur.
(function dialogFallback() {
  if (typeof HTMLDialogElement === "function") return;
  for (const d of document.querySelectorAll("dialog")) {
    const shade = document.createElement("div");
    shade.className = "dlg-yedek-perde";
    shade.hidden = true;
    d.before(shade);
    d.classList.add("dlg-yedek");
    Object.defineProperty(d, "open", { get: () => d.hasAttribute("open") });
    d.showModal = d.show = () => { d.setAttribute("open", ""); shade.hidden = false; };
    d.close = () => {
      if (!d.hasAttribute("open")) return;
      d.removeAttribute("open");
      shade.hidden = true;
      d.dispatchEvent(new Event("close"));
    };
    shade.addEventListener("click", () => d.close());
  }
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") for (const d of document.querySelectorAll("dialog[open]")) d.close();
  });
})();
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
// yeni konuşmada). Okuyucunun kendi seçimiyle (kapsam seçmek) odaklanma sürer.
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)");
function focusInput() { if (finePointer.matches) els.input.focus(); }

const state = { keep: true, questions: null, remaining: null, conversations: [], risaleOnly: false,
  models: [], model: null, short: true };
// S17.2: hesapsız okuyucu: konuşma yalnız tarayıcıda, rehber tarayıcıda, ayarlarda hesap yerine kayıt ve giriş
const GUEST = document.body.dataset.misafir === "1";
const GUEST_TOUR = "sohbet:rehber-goruldu";
// S13.19.1: paylaşılan sayfa (`/p/<kimlik>`): konuşmanın donmuş kopyası sayfaya gömülü gelir, sayfa salt okunurdur
const SHARED = (() => { const n = $("paylasim-veri"); if (!n) return null; try { return JSON.parse(n.textContent); } catch { return null; } })();
// S13.17: öbür kütüphaneler (tefsir, hadis, klasik): okuyucu açar, seçim tarayıcıda kalır; Risale-i Nur hep açık
const KUTUPHANELER = (() => { try { return JSON.parse($("kutuphaneler").dataset.kutuphaneler); } catch { return []; } })();
// S14.4 (kullanıcının kararı, 2026-11-28): genel sayfada (Kur'ân ve Sünnet merkezli) bütün kütüphaneler varsayılan
// açıktır, okuyucu kapatabilir; seçim ayrı anahtarda (eski sayfadaki "yalnız Risale" seçimi taşınmasın). "Yalnız
// Risale-i Nur" (S34, eskiden "Risale-i Nur'dan" modu; anahtarı aynı) okuyucu kapatana kadar sürer, hatırlanır.
const GENEL = document.body.dataset.genel === "1";
const LIB_KEY = GENEL ? "sohbet:kutuphaneler:genel" : "sohbet:kutuphaneler";
const MODE_KEY = "sohbet:mod";
const RISALE_ONLY = "risale";
const ONLY_RISALE = L("Yalnız Risale-i Nur", "Risale-i Nur only");
const libTitle = (id) => (KUTUPHANELER.find((k) => k.id === id) || {}).title || id;
// S16.2 (kullanıcının kararı, 2026-11-29): dar yerde kısa adlar (soru etiketi, seçici satırı)
const SHORT = EN ? { tefsir: "Tafsir", hadis: "Hadith", klasik: "Classical" } : { tefsir: "Tefsir", hadis: "Hadis", klasik: "Klasik" };
const libShort = (id) => SHORT[id] || libTitle(id);
// S13.20: kaynakla saklanan kütüphane adı ve Kur'ân'ın kaynak satırı cevap anındaki dildedir; eski konuşma da sayfanın
// dilinde görünsün (kütüphane adı listeden, Kur'ân'ınki `ayet_isareti.TITLE`/`TITLE_EN`, kaynak satırı SOURCE_*)
const QURAN_TITLE = L("Kur'ân-ı Kerîm", "The Qur'an");
const SOURCE_NAMES = {
  "Türk hattı: risaleoku.com · meal: Türkiye Diyanet Vakfı (Tanzil)": "Turkish script: risaleoku.com · translation: Türkiye Diyanet Vakfı (Tanzil)",
  "Tanzil (Medine Mushafı) · meal: Türkiye Diyanet Vakfı": "Tanzil (Medina Mushaf) · translation: Türkiye Diyanet Vakfı",
};
const sourceName = (name) => {
  if (!name) return name;
  if (EN) return SOURCE_NAMES[name] || name;
  return Object.keys(SOURCE_NAMES).find((k) => SOURCE_NAMES[k] === name) || name;
};
const libName = (src) => (src.library === "kuran" ? QURAN_TITLE
  : KUTUPHANELER.some((k) => k.id === src.library) ? libTitle(src.library) : src.library_title || libTitle(src.library));
const DEFAULT_LIBS = () => (GENEL ? KUTUPHANELER.map((k) => k.id) : []);
const sameSet = (a, b) => a.length === b.length && a.every((x) => b.includes(x));
// Varsayılandan farklı seçimin kısa adı ("Risale · Hadis"); varsayılansa boş. B15.6: Risale kapalıysa adı yok
function libraryTag(ids, mode, risaleOff = false) {
  if (mode === RISALE_ONLY) return GENEL ? ONLY_RISALE : "";
  if (!risaleOff && sameSet([...ids], DEFAULT_LIBS())) return "";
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
// Bu soruda Risale kapalı mı: "Yalnız Risale-i Nur" açar, öbür kütüphane açık değilse açık sayılır
function risaleClosed() {
  return state.risaleOff && !state.risaleOnly && activeLibraries().length > 0;
}
state.libraries = (() => {
  try { const raw = localStorage.getItem(LIB_KEY);
    const v = raw === null ? (GENEL ? KUTUPHANELER.map((k) => k.id) : []) : JSON.parse(raw) || [];
    return v.filter((id) => KUTUPHANELER.some((k) => k.id === id)); } catch { return GENEL ? KUTUPHANELER.map((k) => k.id) : []; }
})();
if (GENEL) { try { state.risaleOnly = localStorage.getItem(MODE_KEY) === RISALE_ONLY; } catch { /* yok */ } }

const saveLibraries = () => { try { localStorage.setItem(LIB_KEY, JSON.stringify(state.libraries)); } catch { /* yalnız bu sayfada */ } };

// Bu soruda açık olacak kütüphaneler: okuyucunun seçimi ve konuşmada kullanılanlar (sunucu da aynısını yapar: `Chat.ask`)
function activeLibraries() {
  if (state.risaleOnly) return [];
  const on = new Set(state.libraries);
  for (const t of (cur && cur.turns) || []) for (const id of t.libraries || []) on.add(id);
  return KUTUPHANELER.filter((k) => on.has(k.id)).map((k) => k.id);
}

// S34: okuyucunun kapsam seçimi. "Kendim seçeyim" kütüphaneleri Ayarlar'da tek tek açar
const SCOPES = [
  ["hepsi", L("Bütün kütüphaneler", "All libraries"), L("Kur'ân, hadis, tefsirler, Risale-i Nur ve klasik eserler", "The Qur'an, hadith, tafsirs, the Risale-i Nur and classical works")],
  ["risale", ONLY_RISALE, L("Siz değiştirene kadar cevaplar yalnız Risale-i Nur'dan gelir", "Answers come only from the Risale-i Nur until you change it")],
  ["kendim", L("Kendim seçeyim", "Let me choose"), L("Kütüphaneleri Ayarlar'da tek tek açıp kapatın", "Turn libraries on and off one by one in Settings")],
];
const allOpen = () => !state.risaleOff && !state.closedGroups.length && sameSet(state.libraries, KUTUPHANELER.map((k) => k.id));
const scopeNow = () => (state.risaleOnly ? "risale" : allOpen() ? "hepsi" : "kendim");
function setRisaleOnly(on) {
  if (state.risaleOnly === on) return;
  state.risaleOnly = on;
  try { localStorage.setItem(MODE_KEY, on ? RISALE_ONLY : ""); } catch { /* yalnız bu sayfada */ }
}

function renderLibraries() {
  $("kutuphaneler").hidden = !KUTUPHANELER.length;
  const ids = activeLibraries();
  const off = risaleClosed();
  // S16.2: hepsi açıksa tek söz, değilse kısa adlar (telefonda tek satır); B15.6: Risale kapalıysa adı yok
  $("kutuphane-ad").textContent = GENEL && state.risaleOnly ? ONLY_RISALE : !ids.length ? "Risale-i Nur"
    : !off && sameSet(ids, KUTUPHANELER.map((k) => k.id)) && !state.closedGroups.length ? L("Bütün kütüphaneler", "All libraries")
    : [...(off ? [] : ["Risale"]), ...ids.map(libShort)].join(" · ");
  scopeButton.classList.toggle("ozel", GENEL ? scopeNow() !== "hepsi" : ids.length > 0);
  scopeButton.setAttribute("aria-label", L("Kütüphaneler: ", "Libraries: ") + [...(off ? [] : ["Risale-i Nur"]), ...ids.map(libTitle)].join(", "));
  scopeList.replaceChildren(...SCOPES.map(([id, title, hint]) => {
    const li = el("li", "kapsam-secenek", `<strong>${esc(title)}</strong><span>${esc(hint)}</span>`);
    li.id = "kapsam-" + id;
    li.setAttribute("role", "option");
    li.setAttribute("aria-selected", String(id === scopeNow()));
    li.addEventListener("click", () => chooseScope(id));
    return li;
  }));
  renderOptionsLabel();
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
  if (GENEL) $("kutuphane-giris").textContent = L("Cevaplar açık kütüphanelerden gelir: önce Kur'ân ve hadis, sonra açıklayanlar.",
    "Answers come from the libraries that are on: first the Qur'an and hadith, then the works that explain them.")
    + (state.risaleOnly ? L(" Şu an “Yalnız Risale-i Nur” seçili. Aşağıda bir değişiklik yaparsanız seçtiğiniz kütüphanelere dönülür.",
      " “Risale-i Nur only” is selected now. If you change anything below, your chosen libraries are used again.") : "");
  const lastOne = () => state.risaleOff ? state.libraries.length <= 1 : false;     // en az bir kütüphane açık kalır
  if (GENEL) {
    row("Risale-i Nur", L("Bediüzzaman Said Nursî'nin eserleri. Kapatırsanız cevaplar öbür kütüphanelerden gelir, Kur'ân her zaman açıktır.",
      "The works of Bediüzzaman Said Nursî. If you turn it off, answers come from the other libraries; the Qur'an is always on."),
      !state.risaleOff, !state.risaleOff && !state.libraries.length, (on) => {
        state.risaleOff = !on; setRisaleOnly(false);
        saveClosed(); renderLibraryChoices(); renderLibraries();
      });
  } else row("Risale-i Nur", L("Bediüzzaman Said Nursî'nin eserleri, her soruda açık.", "The works of Bediüzzaman Said Nursî, on for every question."), true, true);
  for (const k of KUTUPHANELER) {
    const on0 = state.libraries.includes(k.id);
    row(k.title, k.hint, on0, on0 && lastOne(), (on) => {
      state.libraries = on ? [...new Set([...state.libraries, k.id])] : state.libraries.filter((x) => x !== k.id);
      setRisaleOnly(false);
      saveLibraries(); renderLibraryChoices(); renderLibraries();
    });
    if (k.groups && k.groups.length) {                  // B15.7: klasik eserlerin ilim grupları
      const sub = el("div", "kutuphane-gruplar");
      for (const g of k.groups) {
        const label = el("label", "secenek kutuphane-secim grup");
        const input = document.createElement("input");
        input.type = "checkbox"; input.checked = on0 && !state.closedGroups.includes(g.id); input.disabled = !on0;
        input.addEventListener("change", () => {
          setRisaleOnly(false);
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
  if (GENEL && state.risaleOff) box.append(el("p", "small kutuphane-not", L("Risale-i Nur kapalı: “Yalnız Risale-i Nur” seçilirse yine açılır. En az bir kütüphane açık kalır.",
    "The Risale-i Nur is off: choosing “Risale-i Nur only” turns it on again. At least one library stays on.")));
}

// S28.8: telefonda soru kutusunun seçenekleri tek düğmenin ardında; düğme kapsamı ve uzunluğu söyler
function renderOptionsLabel() {
  const parts = [KUTUPHANELER.length ? $("kutuphane-ad").textContent : "", state.short ? L("Özlü", "Concise") : L("Ayrıntılı", "Detailed"), modelName(state.model)].filter(Boolean);
  $("secenek-ozet").textContent = parts.join(" · ");
}
function toggleOptions(open) {
  const box = $("secenekler");
  const on = open ?? !box.classList.contains("acik");
  box.classList.toggle("acik", on);
  $("secenek-ac").setAttribute("aria-expanded", String(on));
}
$("secenek-ac").addEventListener("click", () => toggleOptions());

// S28.8 (onaylanan taslak): geniş ekranda yeni konuşmanın soru kutusu başlığın altında, ekranın ortasında; konuşma
// başlayınca alta iner. Telefonda hep altta. Kutu taşınır, kopyalanmaz (dinleyiciler ve yazılan soru yerinde kalır).
const wideWelcome = window.matchMedia("(min-width: 600px)");
function placeComposer() {
  const home = !els.empty.hidden && wideWelcome.matches ? $("bos-kutu") : $("alt-kutu");
  if (els.form.parentElement === home) return;
  const typing = document.activeElement === els.input;
  home.append(els.form);
  document.body.classList.toggle("kutu-ortada", home.id === "bos-kutu");
  if (typing) els.input.focus({ preventScroll: true });
}
new MutationObserver(placeComposer).observe(els.empty, { attributes: true, attributeFilter: ["hidden"] });
wideWelcome.addEventListener("change", placeComposer);
const scopeButton = $("kapsam-dugme"), scopeList = $("kapsam-liste");
function chooseScope(id) {
  closeScopes();
  setRisaleOnly(id === "risale");
  if (id === "hepsi") {
    state.risaleOff = false; state.closedGroups = []; state.libraries = KUTUPHANELER.map((k) => k.id);
    saveClosed(); saveLibraries();
  }
  renderLibraries();
  if (id === "kendim") openSettings("sekme-kutuphaneler"); else els.input.focus();
}
let scopeActive = 0;
function markActive(i) {
  const items = [...scopeList.children];
  scopeActive = (i + items.length) % items.length;
  items.forEach((li, j) => li.classList.toggle("etkin", j === scopeActive));
  scopeList.setAttribute("aria-activedescendant", items[scopeActive].id);
  items[scopeActive].scrollIntoView({ block: "nearest" });
}
function openScopes() {
  scopeList.hidden = false;
  scopeButton.setAttribute("aria-expanded", "true");
  markActive(Math.max(0, SCOPES.findIndex(([id]) => id === scopeNow())));
  scopeList.focus();
}
function closeScopes(focusButton = false) {
  if (scopeList.hidden) return;
  scopeList.hidden = true;
  scopeButton.setAttribute("aria-expanded", "false");
  if (focusButton) scopeButton.focus();
}
// Yalnız Risale sayfasında (genel değil) kapsam menüsü yok: düğme Ayarlar'ı açar
scopeButton.addEventListener("click", () => (!GENEL ? openSettings("sekme-kutuphaneler") : scopeList.hidden ? openScopes() : closeScopes()));
scopeButton.addEventListener("keydown", (ev) => {
  if (GENEL && (ev.key === "ArrowUp" || ev.key === "ArrowDown")) { ev.preventDefault(); openScopes(); }
});
scopeList.addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowDown") { ev.preventDefault(); markActive(scopeActive + 1); }
  else if (ev.key === "ArrowUp") { ev.preventDefault(); markActive(scopeActive - 1); }
  else if (ev.key === "Home") { ev.preventDefault(); markActive(0); }
  else if (ev.key === "End") { ev.preventDefault(); markActive(-1); }
  else if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); chooseScope(SCOPES[scopeActive][0]); }
  else if (ev.key === "Escape" || ev.key === "Tab") { ev.preventDefault(); closeScopes(true); }
});
document.addEventListener("click", (ev) => { if (!$("kutuphaneler").contains(ev.target)) closeScopes(); });
let cur = { id: null, title: "", turns: [] };    // açık konuşma; turda q, markdown, sources, corrected, feedback, n, a
let busy = false;
// S40: cevap yazılırken başka konuşma açılabilir (cevap sunucuda sürer, sayfa onu kutusuna yazmaya devam eder). `live`
// süren sorudur: owner (konuşması), turn, box (ekrandaki turu), redraw, kept (hesapta saklanacak mı), finished, failed.
// Cevap biterken konuşması açıksa silinir, değilse okuyucu konuşmaya dönene kadar durur (`showLive`, `renderLive`).
// Hesap başına tek cevap yazılır (sunucunun kuralı): yeni soru yine cevabın bitmesini bekler.
let live = null;

function loadLocal() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
}
function saveLocal(conversation = cur) {
  if (conversation.id) return;         // saklanan konuşma sunucuda
  try { localStorage.setItem(KEY, JSON.stringify(conversation.turns)); } catch { /* dolu ya da kapalı: konuşma yalnız sayfada */ }
}

// S26 (1): kişisiz olay sayacı (`sayac.EVENTS`): yalnız olayın adı gider, sunucu gün başına sayar
function track(name) {
  try { navigator.sendBeacon(`${P}olay`, name); } catch { /* sayılmazsa bir şey olmaz */ }
}

async function api(path, body) {
  const r = await fetch(`${P}api/${path}`, body === undefined ? { credentials: "same-origin", headers: DIL } : {
    method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json", ...DIL },
    body: JSON.stringify(body) });
  if (r.status === 401) { location.href = `${P}giris?next=${encodeURIComponent(P)}`; throw new Error(L("Oturum kapandı.", "Your session has ended.")); }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(data.error || L("İstek yerine getirilemedi.", "The request could not be completed."));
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
      return `<button type="button" class="ref${bad}" data-n="${n}" title="${esc(src.cite_as || L("Adresi bulunamadı", "Address not found"))}">[${num(src)}]</button>`;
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
      const why = [...(r.why || []), r.also || "", r.read ? L("bu konuşmada okundu", "read in this conversation") : ""].filter(Boolean).join(" · ");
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
      ? `<p class="small">${L(`ve ${num0(x.total - x.rows.length)} yer daha (listeye alınmadı)`, `and ${num0(x.total - x.rows.length)} more places (not listed)`)}</p>` : "";
    return `<section class="yer-liste" data-q="${esc(x.query || "")}" data-kind="${esc(x.kind || "")}"><h5 dir="auto">${esc(x.title)}</h5>`
      + (x.summary || (x.words || []).length ? `<p class="small">${(x.words || []).length
        ? `${L("Arapça kelimeler", "Arabic words")}: <bdi dir="rtl">${esc(x.words.join("، "))}</bdi>${x.summary ? " · " : ""}` : ""}${esc(x.summary || "")}</p>` : "")
      + `<ol>${rows}</ol>${more}${cut}</section>`;
  }).join("");
  return `<details class="ek yerler" data-side="${esc(data.side || "")}"><summary dir="auto">${esc(data.title || L("Konunun geçtiği yerler", "Where the topic is treated"))}</summary>`
    + `<p class="small">${esc(data.note || "")}</p>${lists}</details>`;
}

function moreLabel(left) {
  return L(`${Math.min(PLACES_STEP, left)} yer daha göster (${num0(left)} kaldı)`, `Show ${Math.min(PLACES_STEP, left)} more places (${num0(left)} left)`);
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
  els.dbody.innerHTML = `<p class="small">${L("Yükleniyor…", "Loading…")}</p>`; els.dtools.replaceChildren();
  els.sideList.hidden = true;
  els.sideText.hidden = false;
  els.back.hidden = false;
  els.sideTitle.textContent = button.closest(".yerler")?.dataset.side || L("Konunun geçtiği yer", "Where the topic is treated");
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
          parts.push(refHtml(r, lib));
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
      if (button.dataset.verse && !SHARED) {
        parts.push(`<p><button type="button" class="yer-incele" data-ref="${esc(ref)}">${L("Bu âyeti incele", "Study this verse")}</button></p>`);
      }
      if ((data.closest || []).length) {
        parts.push(`<h5>${L("Anlamca en yakın cümleler", "Sentences closest in meaning")}</h5>`);
        for (const s of data.closest) parts.push(sentenceP(s, esc(s.text), lib));
      }
      const groups = (data.groups || []).filter((g) => (g.sentences || []).length);
      if (groups.length) parts.push(`<h5>${L("Kelimelerin geçtiği cümleler", "Sentences with the words")}</h5>`);
      for (const g of groups) {
        if (groups.length > 1 || lib !== "risale") {
          parts.push(`<p class="small">${(g.ref || g.id).split(" › ").map((x) => `<bdi>${esc(x)}</bdi>`).join(" › ")}</p>`);
        }
        for (const s of g.sentences) parts.push(sentenceP(s, marked(s.text, s.marks), lib));
        if (g.more) parts.push(`<p class="small">${L("Burada daha çok cümle var, ilk 20 cümle gösterildi.", "There are more sentences here; the first 20 are shown.")}</p>`);
      }
      if (!groups.length && !(data.closest || []).length && !data.verse) {
        parts.push(`<p class="small">${L("Bu yer kelimeyle değil anlamca yakınlığıyla listede, kelimelerin geçtiği cümle yok.", "This place is listed for its closeness in meaning, not for the words; no sentence has the words.")}</p>`);
      }
    }
    els.dbody.innerHTML = parts.join("") || `<p class="small">${L("Metin yok.", "No text.")}</p>`;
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
const VAKIF_MEAL = ["Türkiye Diyanet Vakfı meali", "Türkiye Diyanet Vakfı translation"];   // S13.20: iki dilde
const mealClass = (line) => (VAKIF_MEAL.some((x) => line.startsWith(x)) ? "meal vakif" : "meal");

function markdown(text, refs) {
  const lines = text.replace(/\r/g, "").split("\n");
  const out = [];
  let i = 0;
  const para = [];
  const flush = () => {
    if (para.length) out.push(`<p dir="${textDir(para.join(" ").replace(/\[\[[^\]]+\]\]/g, ""))}">${para.map((l) => inline(l, refs)).join("<br>")}</p>`);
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
      const rtl = isArabic(block.join(" ").replace(/\[\d+\]|\[\[[^\]]+\]\]/g, "")) ? ' dir="rtl"' : "";   // S28.8
      const cls = [quran && "kuran", nums.some((x) => refs.has(Number(x.slice(1, -1)))) && "alinti"].filter(Boolean).join(" ");
      out.push(`<blockquote${cls ? ` class="${cls}"` : ""}${rtl}>${markdown(body.join("\n"), refs)}</blockquote>`);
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
        items.push(`<li dir="${textDir(item.replace(/\[\[[^\]]+\]\]/g, ""))}">${inline(item, refs)}</li>`);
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

// S28.8 (kullanıcının kararı, 2026-12-13): Kaynaklar paneli konuşmada kaynak olunca açılır (yeni konuşmada boş panel
// durmaz); okuyucunun açık ya da kapalı tercihi değişmez.
const hasSources = () => catalog.length > 0;
function isOpen(which) {
  if (which === "right" && !hasSources() && els.sideText.hidden) return false;     // yer listesinden açılan metin kaynaksız cevapta da görünür
  return docked[which].matches ? panels[which] : drawers[which];
}

function layout() {
  for (const which of ["left", "right"]) {
    const node = which === "left" ? els.left : els.side;
    node.classList.toggle("acik", isOpen(which));
  }
  document.body.classList.toggle("sol-yerinde", docked.left.matches && panels.left);
  document.body.classList.toggle("yan-yerinde", docked.right.matches && isOpen("right"));
  els.open.hidden = !hasSources();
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
  return src.library && !(src.cite_as || "").includes(" › ") ? libName(src)
    : splitCite(src.cite_as)[0];
}

function splitCite(cite) {              // "Yol › Bölüm › “İlk kelimeler…” ile başlayan 3 cümle" -> [yol, son parça]
  const i = (cite || "").lastIndexOf(" › ");
  return i < 0 ? [cite || L("Adresi bulunamadı", "Address not found"), ""] : [cite.slice(0, i), cite.slice(i + 3)];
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
  // S13.20: İngilizce cevapta cite_as "3 sentences beginning “…”" biçimindedir: o da sökülür; birim (cümle ya da
  // tefsir ve klasik eserlerin parçası) cite_as'tan
  const part = / ile başlayan \d+ parça$|^\d+ parts beginning /.test(tail) || /\/p\d+(?:\.\.p\d+)?$/.test(piece.first.id || "");
  const incipit = tail.replace(/ ile başlayan \d+ (?:cümle|parça)$/, "").replace(/^\d+ (?:sentences|parts) beginning /, "");
  const count = piece.end - piece.start + 1;
  return count > 1 ? L(`${incipit} ile başlayan ${count} ${part ? "parça" : "cümle"}`,
    `${count} ${part ? "parts" : "sentences"} beginning ${incipit}`) : incipit;
}

function pieceCite(piece) { const l = pieceLabel(piece); return l ? `${piece.header} › ${l}` : piece.header; }

function turnNote(turns) {              // "1. soruda", "1. ve 3. soruda", "1., 2. ve 4. soruda"
  const ns = turns.map((i) => `${i + 1}.`);
  if (EN) return "in question" + (ns.length > 1 ? `s ${ns.slice(0, -1).join(", ").replace(/\./g, "")} and ${ns[ns.length - 1].replace(".", "")}` : ` ${ns[0].replace(".", "")}`);
  return (ns.length > 1 ? `${ns.slice(0, -1).join(", ")} ve ${ns[ns.length - 1]}` : ns[0]) + " soruda";
}

// K4.1 (B18, 2026-12-06): sayfanın meal diye kabul ettiği tırnaktaki söz müellifin değil, nâşirin tercümesidir
const MEAL_NOTE = L("tırnaktaki söz nâşirin meali", "the words in quotation marks are the publisher's translation");

function sourceList(pieces) {           // bölüm başlıklarıyla gruplu; gruplar ilk numaralarının sırasıyla
  const box = el("div", "kaynak-listesi");
  const groups = new Map();
  for (const p of pieces) {
    if (!groups.has(p.header)) groups.set(p.header, []);
    groups.get(p.header).push(p);
  }
  const names = new Set(pieces.map((p) => sourceName(p.first.source_name)).filter(Boolean));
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
      const label = pieceLabel(p) || L("Bölümün tamamı", "The whole section");
      const meta = [names.size > 1 && s.source_name ? `${L("Kaynak", "Source")}: ${esc(sourceName(s.source_name))}` : "",
        p.members.some((m) => m.publisher_meal) ? MEAL_NOTE : "",      // K4.1 (B18)
        cur.turns.length > 1 ? turnNote(p.turns) : ""].filter(Boolean).join(" · ");
      b.innerHTML = `<span class="no">${p.g}</span><span class="yol-metin">${esc(label)}</span>`
        + (meta ? `<span class="kaynak-adi">${meta}</span>` : "");
      li.append(b);                      // âyet ve hadis satırları listede değil, metin panelinde (S13.7)
      if (bad) li.append(el("div", "uyari", L("⚠ Bu alıntı eserlerin metniyle doğrulanamadı.", "⚠ This quotation could not be verified against the text of the works.")));
      ol.append(li);
    }
    group.append(ol);
    box.append(group);
  }
  if (names.size === 1) box.append(el("p", "kaynak-adi", `${L("Kaynak", "Source")}: ${esc([...names][0])}`));
  const credit = titlesCredit(pieces);
  if (credit) box.append(el("p", "kaynak-adi", esc(credit)));
  return box;
}

// S13.20: İngilizce bölüm adları Şükran Vahide'nin tercümesinden: mütercim ve yayınevi listenin altında bir kez anılır
function titlesCredit(pieces) {
  for (const p of pieces) for (const m of p.members) if (m.titles_credit) return m.titles_credit;
  return "";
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
  layout();
}

function showList() {
  els.sideText.hidden = true;
  els.sideList.hidden = false;
  els.back.hidden = true;
  els.sideTitle.textContent = L("Kaynaklar", "Sources");
}

// ------------------------------------------------------------ yeni konuşma: örnek sorular (S13.3)

// S22 (kullanıcının kararı, 2026-12-01): iki liste. Genel liste herkesin sorabileceği sorulardır (kütüphanelerin
// hepsinden: kelâm, ahlâk, belâgat, hadis, âyet); Risale-i Nur'la uğraşanların bilebileceği sorular (bölüm adları,
// temsiller, müellifin hayatı) yalnız Risale listesindedir: Risale sayfasında ve genel sayfada "Yalnız
// Risale-i Nur" seçiliyken. Genel listenin 100 sorusu 156 adaydan seçildi: hepsi abonelikle soruldu (Haiku, dört kütüphane),
// cevaplar puanlandı, en iyileri kaldı (KAYIT.md › S22; adaylar ve puanlar data/interim/ornek-sorular/).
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
// S13.20 (kullanıcının isteği, 2026-12-13): İngilizce sayfanın örnekleri, Türkçe listelerin kategorileriyle (anahtar
// Türkçe kalır: hep bulunan grupları o seçer). Türkçe listeler gibi soruların ölçümüyle seçilmedi, ilk hâl.
const EXAMPLES_EN = [
  ["Konu taraması", ["Where in the Risale-i Nur is compassion discussed, and how?",
    "Which treatises deal with reliance on God (tawakkul)?", "Where is the resurrection discussed in the Risale-i Nur?",
    "Which treatises deal with sincerity (ikhlas)?"]],
  ["Bugünün diliyle", ["What does the Risale-i Nur say to someone who finds life meaningless?",
    "What advice is given to someone who has fallen into despair?", "How can one cope with loneliness?",
    "What does the Risale say to someone who feels they wasted their youth?",
    "How does the Risale console the sorrow of old age?"]],
  ["Bir bölümü anlamak", ["Can you summarise the Ninth Truth of the Tenth Word in simple words?",
    "Can you summarise the first remedies of the Treatise for the Sick?",
    "How does the Twenty-Third Word describe what belief gives a person?",
    "What are the rules of the Treatise on Sincerity?", "Can you explain the discussion of the 'I' (ene) in the Thirtieth Word simply?"]],
  ["Temsiller", ["What does the comparison of the two travellers in the First Word teach?",
    "Can you explain the comparison of the well in the Eighth Word?",
    "What does the comparison of the trade in the Sixth Word teach?",
    "What does the comparison of the twenty-four gold coins in the Fourth Word teach?"]],
  ["Âyetler", ["Where does the Verse of the Throne (Ayat al-Kursi) appear in the Risale-i Nur?",
    "In which contexts are the last verses of Sura Yasin mentioned?",
    "Where does the verse “Every soul shall taste death” appear?"]],
  ["Kelimeler", ["What does “mana-yi harfi” (the indicative meaning) mean, and how is it used in the Risale?",
    "Is there a difference between tafakkur and tadhakkur?", "What does the 'I' (ene) mean in the Risale-i Nur?"]],
  ["Hadisler", ["Where does the hadith about “an hour of reflection” appear in the Risale, and what is its source?",
    "Where does the saying “This world is the field of the hereafter” appear, and what is its source?"]],
  ["Meseleler", ["How can divine determining (qadar) and human free will be reconciled?",
    "Why can misfortunes be good for a person?", "Why are there repetitions in the Qur'an?",
    "What is the proof that angels exist?"]],
  ["Müellifin hayatı", ["How is the change from the Old Said to the New Said described?",
    "How did Bediüzzaman live in Barla?", "How did the writing of the Risale-i Nur begin?"]],
  ["İbadetin hikmeti", ["How does the Ninth Word explain the wisdom of the times of the prayers?",
    "How does the Ramadan Treatise explain the wisdom of fasting?"]],
  ["Esmâ-i Hüsnâ", ["Which names does the Thirtieth Flash describe as the Greatest Name?",
    "How is the name the Compassionate (al-Rahim) seen in the universe?"]],
];
const EXAMPLES_GENERAL_EN = [
  ["Konu taraması", ["How is compassion treated in the sources?", "Which works discuss reliance on God (tawakkul)?",
    "What has been said about patience?", "Where is gratitude discussed?", "What has been said about contentment?",
    "Which works discuss death?", "Where is brotherhood discussed?"]],
  ["Bugünün diliyle", ["How can one find consolation in the sorrow of old age?",
    "How can someone who has lost a child find consolation?", "What should one think of to be patient in illness?",
    "How can the fear of death be overcome?", "What do the sources say about overcoming anger?",
    "What do the sources advise against anxiety and worry?"]],
  ["Âyetler", ["How do the commentators explain the Verse of the Throne (Ayat al-Kursi)?",
    "How has the verse “Every soul shall taste death” been understood?",
    "How is the verse “God is the light of the heavens and the earth” explained?",
    "What does “the straight path” in al-Fatiha mean?",
    "How is the verse “Seek help through patience and prayer” explained?",
    "What does the verse “Hearts find rest only in the remembrance of God” teach?",
    "How do the commentators explain Sura al-Ikhlas?",
    "How is the verse “Indeed, with hardship comes ease” explained?"]],
  ["Kelimeler", ["What does zuhd (renunciation) mean?", "What does ma'rifa (knowledge of God) mean?",
    "How is fitra (the original nature) explained in the sources?", "How do the classical works define tawhid?",
    "What does ihsan mean in the sources?"]],
  ["Hadisler", ["In which books is the hadith “Actions are judged by intentions” found?",
    "In which books is the hadith “Make things easy, do not make them difficult” found?",
    "Is “Paradise lies at the feet of mothers” a hadith?", "In which books is the hadith “Religion is sincere counsel” found?",
    "Where is the hadith “A person is with those they love” found?",
    "In which books is the hadith “Modesty is part of faith” found?"]],
  ["Meseleler", ["How can divine determining (qadar) and human free will be reconciled?",
    "Why can misfortunes be good for a person?", "Why does evil exist?",
    "Why do prayers sometimes seem not to be answered?", "What happens to the soul after death?"]],
  ["Kelâm", ["Does faith increase and decrease?", "What is the proof of prophethood?",
    "What is the relation between reason and revelation?"]],
  ["Kalp ve ahlâk", ["What is sincerity, and how is it gained?", "How can one be freed from arrogance?",
    "How is repentance made?", "How is envy treated?", "What is showing off (riya), and how is one protected from it?"]],
  ["Kur'ân'ın i'câzı", ["What is the inimitability (i'jaz) of the Qur'an?", "What does nazm mean in rhetoric?",
    "What is the difference between simile and metaphor?", "What are the disconnected letters (huruf muqatta'a)?"]],
  ["İbadetin hikmeti", ["What is the wisdom of fasting in Ramadan?", "What is the wisdom of zakat?",
    "What is the wisdom of the prayer?"]],
  ["Esmâ-i Hüsnâ", ["What is the Greatest Name of God?", "How are God's names manifested in the universe?"]],
  ["Tefekkür", ["How does the universe bear witness to God's existence?", "What should a person think of when looking at the sky?",
    "What does reflecting on a bee teach a person?"]],
  ["Âhiret", ["How are the blessings of Paradise described?", "What is intercession (shafa'a)?"]],
  ["Aile ve toplum", ["What has been said about kindness to parents?", "What are the rights of a neighbour?",
    "What has been said about honouring guests?"]],
  ["Siyer", ["What happened at the Battle of the Trench?", "How did the Hijra take place?",
    "How is the Night Journey and Ascension (Mi'raj) described?", "How did the conquest of Mecca take place?",
    "Why did the Muslims emigrate to Abyssinia?"]],
  ["Fıkıh", ["What breaks ablution according to the four schools?", "What are the conditions of marriage according to the schools?",
    "Why did the schools of law reach different views?"]],
];
// S38 (kullanıcının kararı, 2026-12-31): dört örnek kartın yerine iki düğme. "Örnek soru sor" bu listelerden birini
// rastgele sorar (kapsama göre), "Rastgele bir yer aç" eserlerden bir yeri (`rastgele.py`). İkisi de hemen gönderilir.
const examples = () => (!GENEL || state.risaleOnly ? (EN ? EXAMPLES_EN : EXAMPLES) : (EN ? EXAMPLES_GENERAL_EN : EXAMPLES_GENERAL));
const askedExamples = new Set();         // aynı sayfada bir örnek bitmeden yinelenmez
function sampleQuestion() {
  const all = examples().flatMap(([, questions]) => questions);
  let left = all.filter((q) => !askedExamples.has(q));
  if (!left.length) { askedExamples.clear(); left = all; }
  const q = left[Math.floor(Math.random() * left.length)];
  askedExamples.add(q);
  return q;
}

// Kapsam alanları `ask`inkilerle aynı: kapalı kütüphaneden yer gelmez. Yer gelene kadar düğmeler kapalıdır.
async function randomPlace(note) {
  if (busy) return;
  const owner = cur;
  const buttons = document.querySelectorAll("#baslat button, .baska-yer");
  for (const b of buttons) b.disabled = true;
  note.textContent = L("Bir yer açılıyor…", "Opening a passage…");
  try {
    const place = await api("rastgele", { mode: state.risaleOnly ? RISALE_ONLY : "serbest",
      libraries: state.risaleOnly ? [] : [...state.libraries], risale_off: risaleClosed(), closed_groups: [...state.closedGroups] });
    note.textContent = "";
    if (owner !== cur || busy) return;   // bu arada başka konuşma açıldı ya da soru soruldu
    track("rastgele-yer");
    ask(place.question, null, place.id);
  } catch (e) { note.textContent = e.message; }
  finally { for (const b of buttons) b.disabled = busy; }
}

// S38: sorunun üç parçası (metin, adres, soru), `rastgele.compose`un biçiminden
const PLACE_ASK = ["Bu yer ne anlatıyor?", "What is this passage about?"];
function placeParts(q) {
  const m = /^([\s\S]+)\n\n— ([^\n]+)\n\n([^\n]+)$/.exec(q);
  return m && PLACE_ASK.includes(m[3]) ? { text: m[1], address: m[2], ask: m[3] } : null;
}
const LONG_PLACE = 420;                  // bundan uzun metin kısaltılır, "Devamını göster" açar
const onlyArabic = (s) => /[\u0600-\u06FF]/.test(s) && !/[A-Za-zÇĞİÖŞÜçğıöşüÂâÎîÛû]/.test(s);   // karışık paragraf soldan akar
function placeBalloon(parts, id) {
  const box = el("div", "soru-balon yer-balon");
  const text = el("div", "yer-metin");
  for (const line of parts.text.split("\n")) {
    const p = el("p", "", esc(line));
    if (onlyArabic(line)) { p.dir = "rtl"; p.lang = "ar"; }
    text.append(p);
  }
  box.append(text);
  if (parts.text.length > LONG_PLACE) {
    text.classList.add("kisa");
    const more = el("button", "yer-ac", L("Devamını göster", "Show more"));
    more.type = "button";
    more.setAttribute("aria-expanded", "false");
    more.addEventListener("click", () => {
      const short = text.classList.toggle("kisa");
      more.textContent = short ? L("Devamını göster", "Show more") : L("Kısalt", "Show less");
      more.setAttribute("aria-expanded", String(!short));
    });
    box.append(more);
  }
  const [, path, source] = /^(.*?)( \([^()]*\))?$/.exec(parts.address);        // Arapça basamak kendi yönünde, kaynağın adı dışında
  const address = el(id ? "button" : "span", "yer-adres",
    path.split(" › ").map((s) => `<bdi>${esc(s)}</bdi>`).join(" › ") + esc(source || ""));
  if (id) {                              // dokununca metin bağlamıyla panelde
    address.type = "button";
    address.title = L("Bağlamında okuyun", "Read it in its context");
    address.addEventListener("click", () => openText(null, { id, cite_as: parts.address, place: true }));
  }
  box.append(address, el("p", "yer-soru", esc(parts.ask)));
  return box;
}

// S38: simgedeki kitaplar aynanın çevresinde çok yavaş döner (5 dakikada bir tur; ayinedar.org'da bir dakika), ayna
// durur. Çizim site-ayinedar/site.js `orbit`inkiyle aynıdır (tests/test_site_uret.py denetler). Saniyede 10 çizim yeter;
// görünmezken ve hareketi azaltan ayarda durur.
function orbit(svg) {
  const [r0, nibW, hair, nibDeg] = svg.dataset.kalem.split(" ").map(Number);
  const nib = nibDeg * Math.PI / 180, nx = nibW / 2 * Math.cos(nib), ny = nibW / 2 * Math.sin(nib);
  const books = [...svg.querySelectorAll(".kt[data-a]")].map((el) => ({ el, a: +el.dataset.a * Math.PI / 180, r: +el.dataset.r }));
  const f = (v) => v.toFixed(2), r2 = (v) => Math.round(v * 100) / 100;
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const draw = (b, turn) => {
    const a = b.a + turn, c = Math.cos(a), s = Math.sin(a);
    const p0 = [50 + r0 * c, 50 + r0 * s], p1 = [50 + b.r * c, 50 + b.r * s];
    const ex = nx - hair / 2 * s, ey = ny + hair / 2 * c;
    let d = `M${f(p0[0] - ex)},${f(p0[1] - ey)} L${f(p1[0] - ex)},${f(p1[1] - ey)} L${f(p1[0] + ex)},${f(p1[1] + ey)} L${f(p0[0] + ex)},${f(p0[1] + ey)} Z`;
    const perp = Math.abs(-ex * s + ey * c) * 2, skew = perp / (2 * Math.hypot(ex, ey));
    const k = clamp((perp - 3.8) / 0.4) * clamp((skew - 0.58) / 0.065);
    if (k > 0) {
      for (const [u, t, w0] of [[0.76, 0.42, 0.75], [0.68, 0.26, 0.6]]) {
        const at = (tt) => [r2(p0[0] + (p1[0] - p0[0]) * u + ex * tt), r2(p0[1] + (p1[1] - p0[1]) * u + ey * tt)];
        const [x1, y1] = at(-t * k), [x2, y2] = at(t * k), w = w0 * k;
        const n = Math.hypot(x2 - x1, y2 - y1) || 1e-9, hx = -(y2 - y1) / n * w / 2, hy = (x2 - x1) / n * w / 2, r = (w / 2).toFixed(3);
        d += ` M${f(x1 + hx)},${f(y1 + hy)} L${f(x2 + hx)},${f(y2 + hy)} A${r},${r} 0 0 0 ${f(x2 - hx)},${f(y2 - hy)} L${f(x1 - hx)},${f(y1 - hy)} A${r},${r} 0 0 0 ${f(x1 + hx)},${f(y1 + hy)} Z`;
      }
    }
    b.el.setAttribute("d", d);
  };
  const period = 300000, still = matchMedia("(prefers-reduced-motion: reduce)");
  let shown = false, last = 0, turn = 0;
  new IntersectionObserver((es) => { shown = es[es.length - 1].isIntersecting; }).observe(svg);
  const tick = (t) => {
    if (t - last >= 100) {
      if (shown && !still.matches) {
        turn += (Math.min(t - last, 200) / period) * 2 * Math.PI;
        for (const b of books) draw(b, turn);
      }
      last = t;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
for (const svg of document.querySelectorAll("#bos .canli")) orbit(svg);

// ------------------------------------------------------------ cevaplar

const SHOWN_STEPS = 5;                   // beklerken görünen son adımlar

// Canlı düğümü yeni çizime uydurur: aynı kalan düğümlere dokunmaz (fare rengi, seçim, açık ekler korunur), değişeni
// değiştirir, fazlasını siler. Yalnız akıştaki cevap için; küçük bir morphdom.
function morph(live, next) {
  const fold = live.lastElementChild?.matches(".kivrim") ? live.lastElementChild : null;    // kalkık köşe akışta düşmesin
  if (fold) fold.remove();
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
  if (fold) live.append(fold);
}

function sameAttributes(a, b) {
  if (a.attributes.length !== b.attributes.length) return false;
  for (const { name, value } of a.attributes) if (b.getAttribute(name) !== value) return false;
  return true;
}

// Cevap bitince tur kutusu son hâliyle değişir (adımlar katlanır, işaretler numara, âyetler metin olur). Okuyucunun
// baktığı yer kaymasın diye başı ekranda görünen ilk cevap bloğu yeni kutuda metninden bulunur ve aynı yükseklikte
// tutulur; bulunamazsa cevabın başı tutulur. Adımlar katlanınca cevap yukarı çekilir: ekranın üstünde duran soru o zaman
// aşağı inmez, yerinde kalır (S39).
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
  const lowest = Math.max(old.getBoundingClientRect().top, top + (parseFloat(getComputedStyle(old).scrollMarginTop) || 0));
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
  const sunk = fresh.getBoundingClientRect().top - lowest;
  if (sunk > 0) scroller.scrollTop += sunk;
}

function stepList(steps, all = false) {
  const ol = el("ol", "adimlar");
  const shown = all ? steps : steps.slice(-SHOWN_STEPS);
  if (shown.length < steps.length) ol.append(el("li", "daha", L(`${steps.length - shown.length} adım daha`, `${steps.length - shown.length} more steps`)));
  for (const s of shown) ol.append(el("li", "", esc(s)));
  return ol;
}

function stepSummary(steps) {
  const d = el("details", "adim-ozet");
  const reads = steps.filter((s) => s.endsWith(" okunuyor") || s.startsWith("Reading ")).length;
  d.append(el("summary", "", L(`${steps.length} adımda hazırlandı${reads ? ` · ${reads} yer okundu` : ""}`,
    `Prepared in ${steps.length} steps${reads ? ` · ${reads} places read` : ""}`)));
  d.append(stepList(steps, true));
  return d;
}

function renderTurn(turn) {
  const box = el("section", "tur");
  const place = placeParts(turn.q);       // S38: rastgele yer
  const asked = place ? placeBalloon(place, turn.place) : el("div", "soru-balon", esc(turn.q));
  const tag = libraryTag(turn.libraries || [], turn.mode, !!turn.risale_off);      // S16.2: varsayılanda etiket yok, değilse tek ve kısa
  if (tag) asked.prepend(el("span", "soru-etiket", esc(tag)));
  box.append(asked);
  if (turn.markdown && turn.steps && turn.steps.length) box.append(stepSummary(turn.steps));
  const answer = el("div", "cevap");
  box.append(answer);
  if (turn.markdown) {
    const refs = new Map((turn.sources || []).map((s) => [s.n, s]));
    answer.innerHTML = markdown(turn.markdown, refs);
    renderSources(box, turn.sources, turn.lang);
    if (turn.corrected) box.append(el("p", "alt-bilgi", L("Alıntılar denetimde düzeltildi.", "Quotations were corrected when checked.")));
    if (turn.model && state.models.length) box.append(el("p", "alt-bilgi model-bilgi", esc(modelLine(turn))));
    if (!turn.example) {
      const fb = feedbackBox(turn);
      fb.append(shareButton(turn));              // S24 (1): kendi satırında
      box.append(fb);
      if (place) {                               // yalnız son cevapta görünür (CSS)
        const next = el("button", "baska-yer", L("Başka bir yer aç", "Open another passage"));
        const note = el("p", "baslat-durum");
        next.type = "button";
        next.addEventListener("click", () => randomPlace(note));
        box.append(next, note);
      }
    }
  }
  box._turn = turn;
  return box;
}

// ------------------------------------------------------------ geri bildirim (S12.12)

// S26 (3) (kullanıcının kararları, 2026-12-11): "Aradığınızı buldunuz mu?" (Evet 1, Kısmen 0, Hayır -1), yalnız
// konuşmanın son cevabının altında: yeni soru sorulunca cevaplanmamış soru kalkar (CSS `.tur:not(:last-child) .bulundu`).
// S36 (kullanıcının isteği, 2026-12-30): seçince yalnız not kutusu ve "Gönder" açılır, gönderilince hepsi kalkar, yerine
// teşekkür gelir. Seçim düğmeye basınca kaydedilir (telefon uygulaması gibi, Gönder'e basmayanınki de sayılsın), not
// yalnız "Gönder" ile gider. Onay kutusu ("soruyu ve cevabı da gönder") ve "Değiştirin" kaldırıldı.
const FOUND = [[1, L("Evet", "Yes")], [0, L("Kısmen", "Partly")], [-1, L("Hayır", "No")]];

function feedbackBox(turn) {
  const wrap = el("div", "geri");
  const status = el("p", "geri-durum");
  status.setAttribute("aria-live", "polite");
  const thanks = () => { status.classList.remove("hata"); status.textContent = L("Geri bildiriminiz için teşekkürler.", "Thank you for your feedback."); };
  if ([1, 0, -1].includes(turn.feedback)) { thanks(); wrap.append(status); return wrap; }     // önceden verilmiş
  const ask = el("div", "bulundu");
  ask.append(el("span", "bulundu-soru", L("Aradığınızı buldunuz mu?", "Did you find what you were looking for?")));
  const buttons = FOUND.map(([v, label]) => {
    const b = el("button", "bulundu-dugme", label); b.type = "button"; b.dataset.v = v; b.setAttribute("aria-pressed", "false");
    return b;
  });
  ask.append(...buttons);
  wrap.append(ask, status);
  const owner = cur;
  let vote = null, form = null, queue = Promise.resolve();
  const save = async (v, note) => {
    const r = await api("geri-bildirim", { vote: v, note, ...(turn.fid ? { id: turn.fid } : {}),
      ...(owner.id && Number.isInteger(turn.n) ? { conversation: owner.id, n: turn.n } : {}) });
    if (typeof r.id === "number") turn.fid = r.id;
    turn.feedback = v; turn.fnote = note;
    if (owner === cur) saveLocal();
  };
  const enqueue = (v, note) => (queue = queue.catch(() => {}).then(() => save(v, note)));   // sırayla: ilk kayıt numarasını alsın
  const openForm = () => {
    form = el("form", "geri-form");
    const label = L("Not ekleyin (isteğe bağlı)", "Add a note (optional)");
    form.innerHTML = `<textarea rows="3" maxlength="1000" aria-label="${label}" placeholder="${label}"></textarea>
      <button class="geri-gonder">${L("Gönder", "Send")}</button>`;
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const all = [...buttons, ...form.elements];
      for (const x of all) x.disabled = true;
      status.classList.remove("hata"); status.textContent = "";
      try {
        await enqueue(vote, form.querySelector("textarea").value.trim());
        ask.remove(); form.remove(); thanks();
      } catch (err) {                        // not kutuda durur, yeniden gönderilebilir
        for (const x of all) x.disabled = false;
        status.textContent = err.message; status.classList.add("hata");
      }
    });
    ask.after(form);
  };
  for (const b of buttons) b.addEventListener("click", () => {
    const v = Number(b.dataset.v);
    if (v === vote) return;
    vote = v;
    for (const x of buttons) { x.classList.toggle("secili", x === b); x.setAttribute("aria-pressed", String(x === b)); }
    if (!form) openForm();
    enqueue(v, "").catch(() => {});          // gidemezse Gönder yeniden dener, hata orada görünür
  });
  return wrap;
}

// ------------------------------------------------------------ bütün konuşmayı kopyalama (S32)

// Ctrl+A (Mac'te ⌘A) sayfanın tamamını değil yalnız konuşmayı seçer (kullanıcının isteği, 2026-12-28). Kopyada "Âyinedâr
// Sohbet", sorular, cevaplar, Kaynaklar ve "Tefsir ve fetva değildir…" vardır; düğmeler, adımlar, geri bildirim yoktur
// (CSS `NOT_COPIED` ile aynı öğeler seçili görünmez). Yazı yazılan yerde (dolu soru kutusu, not, ayar) tuş her zamanki
// işini yapar. Okuyucu sonra kendisi başka bir yer seçerse kopya da onun seçtiğidir.
const NOT_COPIED = ".geri, .yer-ac, .baska-yer, .baslat-durum, .adim-ozet, .model-bilgi, .soru-etiket, .durum, .adimlar, .yer-daha, details:not([open]), [hidden]";
const isWhole = () => {
  const sel = getSelection();
  if (!sel.rangeCount || sel.isCollapsed) return false;
  const r = sel.getRangeAt(0);
  return r.startContainer === els.list && r.endContainer === els.list && r.startOffset === 0 && r.endOffset === els.list.childNodes.length;
};
document.addEventListener("keydown", (ev) => {
  if (!(ev.ctrlKey || ev.metaKey) || ev.altKey || ev.shiftKey || ev.key.toLowerCase() !== "a" || !els.list.children.length) return;
  if (document.querySelector("dialog[open]")) return;
  const at = document.activeElement;
  if (at && at.matches("input, textarea, select, [contenteditable]") && !(at === els.input && !at.value)) return;
  ev.preventDefault();
  if (at === els.input) at.blur();           // odak boş kutudayken tarayıcı seçimi kopyalamaz
  getSelection().setBaseAndExtent(els.list, 0, els.list, els.list.childNodes.length);
});
document.addEventListener("copy", (ev) => {
  if (!isWhole() || !ev.clipboardData) return;
  const box = el("div", "kopya");
  box.append(el("p", "", `<strong>${L("Âyinedâr Sohbet", "Âyinedâr Chat")}</strong>`));
  for (const n of els.list.childNodes) box.append(n.cloneNode(true));
  box.append(el("p", "", L("Tefsir ve fetva değildir, müellife mal edilmez.", "Not a tafsir or a fatwa, and not to be attributed to the author.")));
  for (const n of box.querySelectorAll(`${NOT_COPIED}, .kivrim`)) n.remove();
  for (const n of box.querySelectorAll(".yer-balon")) {        // S38: metin, adres ve soru ayrı paragraflar
    n.replaceWith(...[...n.querySelectorAll(".yer-metin p, .yer-adres, .yer-soru")].map((x) => {
      const p = el("p"); p.textContent = x.classList.contains("yer-adres") ? `— ${x.textContent}` : x.textContent; if (x.dir) p.dir = x.dir; return p;
    }));
  }
  for (const n of box.querySelectorAll(".soru-balon, .kaynaklar > h4")) {      // paragraf: düz metinde önünde boş satır olur
    const p = el("p"), b = el("strong"); b.textContent = n.textContent; p.append(b); n.replaceWith(p);
  }
  for (const b of box.querySelectorAll("button")) {    // [1] ve kaynak satırı düğmedir, düz metin olur
    const row = b.classList.contains("kaynak"), no = row && b.querySelector(".no");
    if (no) no.textContent = `[${no.textContent.trim()}] `;    // köşeli ayracı CSS çiziyor, kopyaya girmez
    const t = el(row ? "div" : "span", b.className); t.append(...b.childNodes); b.replaceWith(t);
  }
  const rich = box.cloneNode(true);          // biçimli kopya: sayfanın sınıfları ve ayarları olmadan
  for (const n of rich.querySelectorAll("*")) for (const { name } of [...n.attributes]) if (!["dir", "href"].includes(name)) n.removeAttribute(name);
  for (const li of box.querySelectorAll(".cevap li")) {      // düz metne madde işareti ve numara girmez, yazılır
    li.prepend(li.parentElement.localName === "ol" ? `${[...li.parentElement.children].indexOf(li) + 1}. ` : "• ");
  }
  document.body.append(box);                 // satır sonları için ekranda çizilmesi gerekir (`innerText`)
  const text = box.innerText.replace(/\n{3,}/g, "\n\n").trim();
  box.remove();
  ev.clipboardData.setData("text/plain", text);
  ev.clipboardData.setData("text/html", rich.innerHTML);
  ev.preventDefault();
});

// ------------------------------------------------------------ paylaşım (S13.19.1, S24)

// Her cevabın altında "Bu cevabı paylaş" (S24 (1), kullanıcının kararı, 2026-12-11: düğmenin paylaşım olduğu belli
// olsun). Pencerede iki yol: bağlantı (kopyala, cihazın paylaş menüsü) ve WhatsApp (bağlantı oluşturulur, WhatsApp
// mesajı hazır açılır). Instagram'a alıntı kartı (S24 (2)) kullanıcının kararıyla kaldırıldı (2026-12-11, B22 (7));
// Instagram'dan gelen yine bağlantıyla gelir (`?k=ig`, uygulama içi tarayıcı şeridi). Bağlantıda konuşmanın bu cevaba kadarki
// kısmı ya da yalnız bu cevap donmuş bir kopya olarak paylaşılır. Saklanan konuşmada sunucu turları kendisi okur;
// saklanmayanda tarayıcı sunucunun imzaladığı turları geri gönderir. Açılan bağlantı turda durur
// (`turn.shared[kapsam]`); hesapsızda kaldırma anahtarı da.
const SHARE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5M5 12v7a2 2 0 0 0 2 '
  + '2h10a2 2 0 0 0 2-2v-7"/></svg>';
const shareDlg = $("paylas");
let shareTurn = null, shareWay = "baglanti";

function shareButton(turn) {
  const row = el("div", "paylas-satir");
  const b = el("button", "paylas-dugme", `${SHARE_ICON}<span>${L("Bu cevabı paylaş", "Share this answer")}</span>`);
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
  const link = shareWay === "baglanti", wa = shareWay === "whatsapp";
  for (const b of shareDlg.querySelectorAll(".paylas-yol")) {
    const on = b.dataset.yol === shareWay;
    b.classList.toggle("secili", on); b.setAttribute("aria-pressed", String(on));
  }
  $("paylas-kapsam").hidden = cur.turns.indexOf(shareTurn) <= 0;
  $("paylas-baglanti").hidden = !link;
  $("paylas-whatsapp").hidden = !wa;
  $("paylas-sonuc").hidden = !made;
  $("paylas-olustur").hidden = !!made;
  if (made) $("paylas-adres").value = made.url;
  $("paylas-sistem").hidden = !(made && navigator.share);
}

function openShare(turn) {
  shareTurn = turn; shareWay = "baglanti";
  const i = cur.turns.indexOf(turn);
  if (i > 0) {
    $("paylas-sayi").textContent = L(`${i + 1} soru ve cevabı`, `${i + 1} questions and their answers`);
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
      shareStatus(L("Bu cevap paylaşılamıyor: paylaşım özelliğinden önce verilmiş. Soruyu yeniden sorup yeni cevabı "
        + "paylaşabilirsiniz.", "This answer cannot be shared: it was given before sharing existed. Ask the question again "
        + "and share the new answer."), true);
      return null;
    }
    body = { scope, turns: list.map((t) => ({ seal: t.seal, sig: t.sig })) };
  }
  $("paylas-olustur").disabled = $("paylas-wa").disabled = true;
  shareStatus(L("Bağlantı hazırlanıyor…", "Preparing the link…"));
  try {
    const r = await api("paylas", body);
    const made = { id: r.id, url: r.url, ...(r.key ? { key: r.key } : {}) };
    turn.shared = { ...(turn.shared || {}), [scope]: made };
    saveLocal();
    showShare();
    shareStatus(shareWay === "baglanti" ? L("Bağlantı hazır. Kopyalayıp istediğiniz yere gönderebilirsiniz.", "The link is ready. Copy it and send it wherever you like.") : "");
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
  shareStatus(L("WhatsApp açıldı. Kime göndereceğinizi orada seçersiniz.", "WhatsApp has opened. Choose the recipient there."));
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
  try { await navigator.clipboard.writeText(input.value); shareStatus(L("Bağlantı kopyalandı.", "Link copied.")); }
  catch { input.select(); shareStatus(L("Bağlantıyı seçtik, kopyalayabilirsiniz.", "The link is selected; you can copy it.")); }
});
$("paylas-sistem").addEventListener("click", () => {
  track("paylasim-sistem");
  navigator.share({ title: cur.title || L("Sohbet", "Chat"), url: $("paylas-adres").value }).catch(() => {});
});
$("paylas-kaldir").addEventListener("click", async () => {
  const scope = shareScope(), made = shareTurn.shared && shareTurn.shared[scope];
  if (!made) return;
  try {
    await api("paylasim/sil", { id: made.id, ...(made.key ? { key: made.key } : {}) });
    delete shareTurn.shared[scope];
    saveLocal();
    showShare();
    shareStatus(L("Bağlantı kaldırıldı, artık açılmaz.", "The link was removed and no longer opens."));
  } catch (e) {
    shareStatus(e.message, true);
  }
});

// Ayarlar › Konuşmalar: hesabın açtığı bağlantılar
async function renderShares() {
  const box = $("paylasimlar");
  if (GUEST) { box.closest(".paylasim-ayar").hidden = true; return; }
  box.innerHTML = `<li class="small">${L("Yükleniyor…", "Loading…")}</li>`;
  try {
    const { shares } = await api("paylasimlar");
    box.innerHTML = "";
    if (!shares.length) { box.append(el("li", "small", L("Henüz bağlantı paylaşmadınız.", "You have not shared any links yet."))); return; }
    for (const s of shares) {
      const li = el("li", "");
      const a = el("a", "", esc(s.title)); a.href = s.url; a.target = "_blank"; a.rel = "noopener";
      const when = el("span", "small", ` · ${new Date(s.created * 1000).toLocaleDateString(LOCALE)} `);
      const del = el("button", "ghost tehlike", L("Kaldır", "Remove")); del.type = "button";
      del.addEventListener("click", async () => {
        del.disabled = true;
        try {
          await api("paylasim/sil", { id: s.id });
          li.remove();
          for (const t of cur.turns) {
            for (const k of Object.keys(t.shared || {})) if (t.shared[k].id === s.id) delete t.shared[k];
          }
          if (!box.children.length) box.append(el("li", "small", L("Henüz bağlantı paylaşmadınız.", "You have not shared any links yet.")));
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
  const day = new Date(SHARED.created * 1000).toLocaleDateString(LOCALE, { day: "numeric", month: "long", year: "numeric" });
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
      note.textContent = L("Bildiriminiz ekibe ulaştı. Teşekkürler.", "Your report reached the team. Thank you.");
    } catch (e) { b.disabled = false; note.textContent = e.message; }
  });
}

// ------------------------------------------------------------ açık konuşma

function renderTitle() {
  els.title.textContent = cur.title || L("Yeni konuşma", "New conversation");
  if (!cur.id && !state.keep && cur.turns.length) {
    els.title.append(el("span", "gecici", L("· yalnız bu tarayıcıda", "· only in this browser")));
  }
  document.title = `${cur.title ? cur.title + " · " : ""}${L("Sohbet", "Chat")}`;
}

function renderAll() {
  numberSources();
  els.list.innerHTML = "";
  cur.turns.forEach((t, i) => { const box = renderTurn(t); box._index = i; els.list.append(box); });
  const here = live && live.owner === cur ? live : null;
  const waiting = !!here && !cur.turns.includes(here.turn);     // süren ya da hata veren cevap: kutusu olduğu gibi durur
  if (waiting) els.list.append(here.box);
  els.empty.hidden = cur.turns.length > 0 || waiting;
  if (here && here.finished) live = null;                       // okuyucu cevaba döndü
  renderSide();
  renderTitle();
  renderHistory();
  renderLibraries();
  renderLive();
  if (waiting && !here.finished) here.redraw();                 // uzaktayken gelen kaynakların numaraları
}

// S40: başka konuşmadayken soru kutusunun üstünde süren cevabın durumu ve ona dönüş; yeni soru düğmelerinin kilidi
function renderLive() {
  els.send.disabled = busy;
  for (const b of document.querySelectorAll("#baslat button, .baska-yer")) b.disabled = busy;
  els.fresh.disabled = busy && !live?.kept;                     // geçici konuşmada "Yeni" süren cevabı silerdi
  const away = !!live && live.owner !== cur;
  $("suren").hidden = !away;
  if (!away) return;
  $("suren-yazi").textContent = !live.finished
    ? L("Önceki sorunuzun cevabı yazılıyor. Bitince yeni soru sorabilirsiniz.", "The answer to your previous question is being written. You can ask again when it is finished.")
    : live.failed ? L("Önceki sorunuzun cevabı alınamadı.", "The answer to your previous question could not be received.")
      : L("Önceki sorunuzun cevabı hazır.", "The answer to your previous question is ready.");
}
$("suren-don").addEventListener("click", () => showLive());

function showLive({ push = true } = {}) {
  if (!live) return;
  if (!docked.left.matches) closeDrawers();
  if (live.owner === cur) return;
  cur = live.owner;
  const kept = cur.id && state.conversations.find((c) => c.id === cur.id);
  if (kept) cur.title = kept.title;                             // uzaktayken adı değişmiş olabilir
  showOpened(push);
}

function showOpened(push) {                                     // açılan konuşma: adres, liste, son tur ekranda
  if (!cur.id) setHash(null);
  else if (push && location.hash !== `#k/${cur.id}`) history.pushState(null, "", `#k/${cur.id}`);
  showList();
  renderAll();
  const last = els.list.lastElementChild;
  if (last) last.scrollIntoView({ block: "start" });
}

function setHash(id) {
  const want = id ? `#k/${id}` : "";
  if (location.hash !== want) history.replaceState(null, "", want || location.pathname + location.search);
}

function newConversation({ force = false } = {}) {
  if (busy && !live?.kept && !force) return;
  cur = { id: null, title: "", turns: [] };
  if (!state.keep) saveLocal();                          // geçici konuşmada "Yeni" eskisini siler
  setHash(null);
  showList();
  $("baslat-durum").textContent = "";
  renderAll();
  if (!docked.left.matches) closeDrawers();
  focusInput();
}

async function openConversation(id, { push = true } = {}) {
  if (!id) return;
  if (live && live.owner.id === id) { showLive({ push }); return; }
  if (!docked.left.matches) closeDrawers();
  if (cur.id === id && !cur.example) return;
  const mine = cur = { id, title: "", turns: [] };     // yüklenirken başka konuşma açılırsa bu yanıt çizilmez
  els.list.innerHTML = `<p class="yukleniyor">${L("Konuşma açılıyor…", "Opening the conversation…")}</p>`;
  els.empty.hidden = true;
  renderLive();
  try {
    const data = await api(`konusma?id=${encodeURIComponent(id)}`);
    if (cur !== mine) return;
    Object.assign(mine, { title: data.title, turns: data.turns });
  } catch (e) {
    if (cur !== mine) return;
    cur = { id: null, title: "", turns: [] };
    renderAll();
    els.list.innerHTML = `<p class="hata">${esc(e.message)}</p>`;
    els.empty.hidden = true;
    setHash(null);
    return;
  }
  showOpened(push);
}

window.addEventListener("popstate", () => {
  const m = location.hash.match(/^#k\/([\w-]+)$/);
  if (m) openConversation(m[1], { push: false });
  else if (location.hash === "#ornek") openExample({ push: false });
  else if (live && !live.owner.id) showLive();          // henüz adresi olmayan, cevabı yazılan konuşma
  else if (cur.id || cur.example) newConversation();
});

// ------------------------------------------------------------ sol panel: geçmiş konuşmalar

const GROUPS = EN ? [["Today", 0], ["Yesterday", 1], ["Last 7 days", 7], ["Last 30 days", 30], ["Older", Infinity]]
  : [["Bugün", 0], ["Dün", 1], ["Son 7 gün", 7], ["Son 30 gün", 30], ["Daha eski", Infinity]];

function groupOf(ts) {
  const start = new Date(); start.setHours(0, 0, 0, 0);
  const days = Math.max(0, Math.ceil((start.getTime() / 1000 - ts) / 86400));
  return GROUPS.find(([, limit]) => days <= limit)[0];
}

function renderHistory() {
  els.history.innerHTML = "";
  if (HAS_EXAMPLE) {                                    // S13.23.6: örnek konuşma hep en üstte
    const ul = el("ul", "ornek-liste");
    const li = el("li", cur.example ? "secili" : "");
    const open = el("button", "ac", `<span class="ornek-etiket">${L("Örnek", "Example")}</span> ${esc(EXAMPLE_TITLE)}`);
    open.type = "button";
    open.title = L("Sayfanın nasıl çalıştığını gösteren örnek konuşma", "An example conversation showing how the page works");
    open.addEventListener("click", () => openExample());
    li.append(open);
    ul.append(li);
    els.history.append(ul);
  }
  if (GUEST) {
    /* S28.8: hesap önerisi sol panelin altındaki kartta */
  } else if (!state.keep) {
    els.history.append(el("p", "small bilgi", L("Saklama kapalı: yeni konuşmalar yalnız bu tarayıcıda durur. "
      + "Ayarlardan açabilirsiniz.", "Keeping is off: new conversations stay only in this browser. You can turn it on in Settings.")));
  }
  if (live && !live.owner.id) {                         // S40: cevabı yazılan yeni konuşma henüz listede yok
    const at = placeParts(live.turn.q);
    const ul = el("ul"), li = el("li", live.owner === cur ? "secili" : "");
    const open = el("button", "ac");
    open.type = "button";
    open.append(liveTag(), ` ${at ? at.address : live.turn.q}`);
    if (live.owner === cur) open.setAttribute("aria-current", "page");
    open.addEventListener("click", () => showLive());
    li.append(open);
    ul.append(li);
    els.history.append(ul);
  }
  if (!state.conversations.length) {
    if (state.keep && !live) els.history.append(el("p", "small bilgi", L("Konuşmalarınız burada listelenir.", "Your conversations are listed here.")));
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

const liveTag = () => el("span", "ornek-etiket", !live.finished ? L("Yazılıyor", "Writing")
  : live.failed ? L("Alınamadı", "Failed") : L("Cevap hazır", "Answer ready"));

function historyItem(c) {
  const li = el("li", c.id === cur.id ? "secili" : "");
  const open = el("button", "ac");
  open.type = "button";
  const mine = live && live.owner.id === c.id;
  if (mine) open.append(liveTag(), ` ${c.title}`); else open.textContent = c.title;
  open.title = c.title;
  if (c.id === cur.id) open.setAttribute("aria-current", "page");
  open.addEventListener("click", () => openConversation(c.id));
  const tools = el("div", "islem");
  const pen = el("button", "ikon", PEN); pen.type = "button"; pen.setAttribute("aria-label", L(`Adını değiştir: ${c.title}`, `Rename: ${c.title}`));
  pen.title = L("Adını değiştir", "Rename");
  const bin = el("button", "ikon", BIN); bin.type = "button"; bin.setAttribute("aria-label", L(`Sil: ${c.title}`, `Delete: ${c.title}`));
  bin.title = L("Sil", "Delete");
  bin.disabled = !!mine && !live.finished;               // cevabı yazılan konuşma bitmeden silinmez
  tools.append(pen, bin);
  li.append(open, tools);

  pen.addEventListener("click", () => {
    const input = el("input");
    input.value = c.title;
    input.maxLength = 80;
    input.setAttribute("aria-label", L("Konuşmanın adı", "Name of the conversation"));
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
    ask.append(el("span", "", L("Silinsin mi?", "Delete it?")));
    const yes = el("button", "dolu-tehlike", L("Sil", "Delete")); yes.type = "button";
    const no = el("button", "ghost", L("Vazgeç", "Cancel")); no.type = "button";
    ask.append(yes, no);
    li.replaceChildren(ask);
    no.focus();
    no.addEventListener("click", renderHistory);
    yes.addEventListener("click", async () => {
      yes.disabled = true;
      try {
        await api("konusma/sil", { id: c.id });
        state.conversations = state.conversations.filter((x) => x.id !== c.id);
        if (live && live.finished && live.owner.id === c.id) { live = null; renderLive(); }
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

// S17.2: hesapsız okuyucuya hesap önerisi. S28.8 (kullanıcının kararı, 2026-12-13): üstteki şerit kalktı, öneri sol
// panelin altında küçük bir kart; sınır dolunca sunucunun iletisi cevabın yerinde, hesap açma düğmesiyle
// (`limitNotice`). Hak sayısı söylenmez (kullanıcının kararı, 2026-11-29): okuyucu sınıra varınca hesap açar, hesapta
// kendi hakkını görür.
function renderGuest() {
  $("misafir").hidden = !GUEST;
  if (GUEST) {                            // S28.8: sol alt Ayarlar'ı açar; hesap önerisi yukarıdaki kartta
    els.settingsOpen.querySelector(".eposta").textContent = L("Ayarlar", "Settings");
    els.settingsOpen.querySelector(".avatar").hidden = true;
  }
}

function limitNotice(message) {
  const box = el("div", "hak-doldu");
  box.setAttribute("role", "status");
  box.append(el("p", "", esc(message)),
    el("p", "misafir-dugmeler", `<a class="dugme" href="${P}kayit">${L("Hesap oluşturun", "Create an account")}</a> <a href="${P}giris">${L("Giriş", "Sign in")}</a>`));
  return box;
}

function renderQuota() {
  renderGuest();
  if (GUEST || state.questions === null || state.remaining === null) { els.quota.hidden = true; return; }   // misafirde şeritte
  els.quota.hidden = false;
  els.quota.textContent = L(`Bugünkü soru hakkı: ${state.remaining}/${state.questions}`, `Questions left today: ${state.remaining}/${state.questions}`);
  els.quota.classList.toggle("bitti", state.remaining <= 0);
  els.quota.title = state.remaining > 0 ? L("Bugün sorabileceğiniz soru sayısı", "The number of questions you can ask today") : L("Yarın yeniden sorabilirsiniz", "You can ask again tomorrow");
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
  tab.append(el("h3", "", L("Hesap açmadan kullanıyorsunuz", "You are using the chat without an account")),
    el("p", "small", L("Hesap açarsanız konuşmalarınız saklanır. Yalnız e-posta adresiniz gerekir.", "With an account, your conversations are kept. Only your e-mail address is needed.")),
    el("p", "", `<a class="dugme" href="${P}kayit">${L("Hesap oluşturun", "Create an account")}</a> <a href="${P}giris">${L("Giriş", "Sign in")}</a>`));
  els.keep.disabled = true;
  els.keep.checked = false;
  if (els.keep.closest("label")) els.keep.closest("label").after(el("p", "small bilgi",
    L("Konuşmalar hesap açınca saklanır. Şimdilik yalnız bu tarayıcıda durur.", "Conversations are kept once you open an account. For now they stay only in this browser.")));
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
    live = null;                                         // sunucu süren cevabı da durdurur
    newConversation({ force: true });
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
  const quote = ev.target.closest("blockquote.alinti");
  if (!target && quote) {
    const picked = getSelection();                       // alıntıdan söz seçen okuyucuya kaynak açılmaz
    if (!picked.isCollapsed && quote.contains(picked.anchorNode)) return;
    target = quote.querySelector(".ref");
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

// ------------------------------------------------------------ alıntının sayfası (S32)

// Alıntı kartının sağ üst köşesi kıvrıktır (duran hâli sohbet.css'te). Fare üstüne gelince kıvrım kâğıt gibi biraz
// büyür, dokununca kaynak hemen açılır (sayfanın baştan sona çevrilmesi yayında denendi, kullanıcı geri aldı,
// 2026-12-28). Kâğıdın hesabı: sağ üst köşe C=(w,0), P=(w-a,b) noktasına çekilir, kat yeri CP'nin orta dikmesidir. Onun
// sağındaki parça gider (altından sonraki sayfa görünür), kat yerinden yansıyan hâli kâğıdın arkasıdır. Kartın köşesine
// eklenen küçük bir SVG'dir (CORNER), hareket bitince kaldırılır.
const REST = [22, 22], LIFT = [37, 37], CORNER = 44;
const still = window.matchMedia("(prefers-reduced-motion: reduce)");
const folds = new Map();                 // kart -> kıvrımı (yalnız hareket ederken)
let foldFrame = 0, foldSeen = 0, foldNo = 0;

function foldPaths(a, b, w = CORNER, h = CORNER) {   // {gone, back, mid, n, len}: giden parça, kâğıdın arkası, kat yeri ve yönü
  const len = Math.hypot(a, b), n = [a / len, -b / len], mid = [w - a / 2, b / 2];
  const side = (p) => (p[0] - mid[0]) * n[0] + (p[1] - mid[1]) * n[1];
  const box = [[0, 0], [w, 0], [w, h], [0, h]], gone = [];
  box.forEach((p, i) => {
    const q = box[(i + 1) % 4], x = side(p), y = side(q);
    if (x >= 0) gone.push(p);
    if (x * y < 0) gone.push([p[0] + (q[0] - p[0]) * x / (x - y), p[1] + (q[1] - p[1]) * x / (x - y)]);
  });
  const back = gone.map((p) => { const d = 2 * side(p); return [p[0] - d * n[0], p[1] - d * n[1]]; });
  const line = (pts) => pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("L");
  const tip = gone.findIndex((p) => p[0] === w && p[1] === 0), size = back.length;      // çekilen uç yuvarlaktır
  const near = (q) => {
    const t = back[tip], d = Math.hypot(q[0] - t[0], q[1] - t[1]) || 1, r = Math.min(6 + len * .05, d * .45) / d;
    return [t[0] + (q[0] - t[0]) * r, t[1] + (q[1] - t[1]) * r];
  };
  const rest = Array.from({ length: size - 1 }, (_, i) => back[(tip + 1 + i) % size]);
  const from = near(rest[0]), to = near(rest[size - 2]);
  return { mid, n, len, gone: `M${line(gone)}Z`, back: `M${line([from, ...rest, to])}Q${line([back[tip]])} ${line([from])}Z` };
}

function foldOf(card) {
  let f = folds.get(card);
  if (f) return f;
  const i = ++foldNo, page = `x="-40" width="${CORNER + 40}" height="${CORNER + 40}" rx="12"`;      // yalnız sağ üst köşesi görünür
  const stop = (at, cls) => `<stop offset="${at}" class="${cls}"/>`;       // renkler CSS'te: CSP satır içi biçimi engeller
  card.insertAdjacentHTML("beforeend", `<svg class="kivrim" width="${CORNER}" height="${CORNER}" aria-hidden="true"><defs>`
    + `<linearGradient id="kv-a${i}" gradientUnits="userSpaceOnUse">${stop(0, "k-golge")}${stop(.3, "k-isik")}${stop(1, "k-arka")}</linearGradient>`
    + `<linearGradient id="kv-b${i}" gradientUnits="userSpaceOnUse">${stop(0, "k-koyu")}${stop(1, "k-yok")}</linearGradient>`
    + `<clipPath id="kv-c${i}"><path/></clipPath></defs>`
    + `<g clip-path="url(#kv-c${i})"><rect class="sayfa-alti" ${page}/><rect fill="url(#kv-b${i})" ${page}/>`
    + `<rect class="cizgi" x="-40.5" y=".5" width="${CORNER + 40}" height="${CORNER + 40}" rx="11.5"/></g>`
    + `<path class="kat" fill="url(#kv-a${i})"/></svg>`);
  const svg = card.lastElementChild, [ga, gb] = svg.querySelectorAll("linearGradient");
  f = { card, svg, ga, gb, cut: svg.querySelector("clipPath path"), kat: svg.querySelector(".kat"), at: [...REST], v: [0, 0], goal: REST };
  folds.set(card, f);
  drawFold(f);
  return f;
}

function drawFold(f) {
  const p = foldPaths(...f.at);
  f.cut.setAttribute("d", p.gone);
  f.kat.setAttribute("d", p.back);
  const run = (g, r) => { for (const [k, x] of [["x1", p.mid[0]], ["y1", p.mid[1]], ["x2", p.mid[0] + p.n[0] * r], ["y2", p.mid[1] + p.n[1] * r]]) g.setAttribute(k, x.toFixed(1)); };
  run(f.ga, -Math.min(p.len / 2, 90));
  run(f.gb, Math.min(p.len / 2, 40));
}

function dropFold(f) { folds.delete(f.card); f.svg.remove(); }

function runFolds(now) {
  const dt = Math.min(.032, (now - foldSeen) / 1000); foldSeen = now;
  let moving = false;
  for (const f of [...folds.values()]) {
    if (!f.svg.isConnected) { dropFold(f); continue; }      // akışta blok yenilendi
    let near = true;
    for (let k = 0; k < 2; k++) {
      f.v[k] += (170 * (f.goal[k] - f.at[k]) - 26 * f.v[k]) * dt;
      f.at[k] += f.v[k] * dt;
      if (Math.abs(f.v[k]) > .6 || Math.abs(f.goal[k] - f.at[k]) > .15) near = false;
    }
    if (near && f.goal === REST) { dropFold(f); continue; }
    drawFold(f);
    if (!near) moving = true;
  }
  foldFrame = moving ? requestAnimationFrame(runFolds) : 0;
}

function moveFolds() { if (!foldFrame) { foldSeen = performance.now(); foldFrame = requestAnimationFrame(runFolds); } }

function lift(card, up) {
  if (still.matches || (!up && !folds.has(card))) return;
  const f = foldOf(card);
  f.goal = up ? LIFT : REST;
  moveFolds();
}

for (const [type, up] of [["pointerover", true], ["pointerout", false]]) {
  els.list.addEventListener(type, (ev) => {
    const card = ev.pointerType === "mouse" && ev.target.closest("blockquote.alinti");
    if (card && !card.contains(ev.relatedTarget)) lift(card, up);
  });
}

els.sideList.addEventListener("click", (ev) => {
  const b = ev.target.closest(".kaynak");
  if (!b) return;
  const piece = catalog.find((p) => p.g === Number(b.dataset.g));
  if (piece) openText(piece);
});
els.dbody.addEventListener("click", (ev) => {          // A5.4: "Bu âyeti incele" soruyu yazar, okuyucu gönderir
  const b = ev.target.closest(".yer-incele");
  if (!b) return;
  els.input.value = L(`${b.dataset.ref} âyetini incele`, `Study the verse ${b.dataset.ref}`);
  els.input.dispatchEvent(new Event("input"));
  if (!docked.right.matches) closeDrawers();
  els.input.focus();
});
els.back.addEventListener("click", () => { showList(); layout(); });      // kaynaksız cevapta liste yok, panel kapanır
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
  els.dpath.textContent = cite || L("Adresi bulunamadı", "Address not found");
  els.dsource.textContent = src.source_name ? `${L("Kaynak", "Source")}: ${sourceName(src.source_name)}` : "";
  els.dbody.innerHTML = `<p class="small">${L("Yükleniyor…", "Loading…")}</p>`; els.dtools.replaceChildren();
  els.sideList.hidden = true;
  els.sideText.hidden = false;
  els.back.hidden = false;
  els.sideTitle.textContent = src.place ? L("Metin", "Text") : `[${num(src)}]`;      // S38: sorudaki yer kaynak değildir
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
      ? `${data.section_ref} › ${pieceLabel(piece)}` : data.section_ref || cite || L("Adresi bulunamadı", "Address not found");
    els.dbody.replaceChildren();
    if (src.unverified) els.dbody.append(el("p", "uyari", L("⚠ Alıntının sözleri bu cümlelerde ve eserlerin başka bir yerinde bulunamadı, cevabın gösterdiği yer bu.", "⚠ The words of the quotation were not found in these sentences or anywhere else in the works; this is the place the answer gave.")));
    const flow = tx("div", "");
    flow.id = "metin-akis";
    flow.append(readingNodes(data.sentences || [], textLib, strong));
    els.dbody.append(flow);
    if (!flow.childNodes.length) els.dbody.append(tx("p", "small", L("Metin yok.", "No text.")));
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

// S42 (kullanıcının kararı, 2027-01-01): cümlenin altındaki âyet, hadis ve meal satırı; meal kendi Arapça ibaresiyle
// başlar (`sohbet._ref_rows`). Uygulamadaki düz yazısı `sohbet.ref_line`: ikisi aynı satırı verir.
function refHtml(r, lib) {
  const name = L("nâşirin meali", "publisher's translation");
  if (!r.ibare) {
    const line = [r.line, r.meal ? `${name}: ${r.meal}` : r.publisher ? name : ""].filter(Boolean).join(" · ");
    return line ? `<p class="${mealClass(line)}" dir="ltr">${esc(line)}</p>` : "";
  }
  const ham = lib === "risale" && RISALE_HAMDULLAH.test(r.ibare);
  const ibare = `<bdi class="ibare${ham ? " kuran" : ""}" dir="rtl">${esc(ham ? quranText(r.ibare, true) : r.ibare)}</bdi>`;
  const rest = [r.line, r.publisher ? name : ""].filter(Boolean).map(esc);
  return `<p class="meal ibareli" dir="ltr">${[r.meal ? `${ibare} : ${esc(r.meal)}` : ibare, ...rest].join(" · ")}</p>`;
}

function readingNodes(sentences, lib, strong) {   // cümleler paragraflarında; bölüm değişince başlık
  const frag = document.createDocumentFragment();
  let group = null, words = "";
  for (const s of sentences) {
    if (s.heading && s.heading.length) { frag.append(tx("h5", "ara-baslik", s.heading.join(" › "))); group = null; }
    if (!group || !s.p || group.dataset.p !== s.p) {
      group = tx("div", "paragraf");
      words = "";
      if (s.p) group.dataset.p = s.p;
      frag.append(group);
    }
    words += ` ${s.text || ""}`;
    // S42: paragrafın yönü bütün cümlelerine göre. `dir="auto"` burada işe yaramaz: tarayıcı kendi `dir`i olan cümleleri
    // saymaz, Arapça paragraf soldan sağa kalıyor, aynı satıra düşen iki cümlenin sırası ters dönüyordu. `dir` değil biçem:
    // `[dir="rtl"]` yazı tipini ve boyunu da değiştirir.
    group.style.direction = AR_LETTER.test((words.match(/\p{L}/u) || [""])[0]) && textDir(words, lib) === "auto" ? "rtl" : "ltr";
    const ham = lib === "risale" && RISALE_HAMDULLAH.test(s.text || "");     // B9: Risale'nin Kur'ân işaretleri
    const body = esc(ham ? quranText(s.text, true) : s.text);
    const mark = !s.target ? body : strong(s.id) ? `<mark>${body}</mark>` : `<mark class="acik">${body}</mark>`;
    let html = sentenceP(s, mark, lib, ham ? " kuran" : "");
    for (const r of s.refs || []) {    // "Âyet: …" / "Hadis: … (doğrulanmadı)" ve nâşirin meali (S13.7)
      html += refHtml(r, lib);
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
    const label = m && m[1] === "s" ? L("Şerh", "Commentary") : notes > 1 && m ? L(`Hâşiye ${m[2]}`, `Footnote ${m[2]}`) : L("Hâşiye", "Footnote");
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
    const b = tx("button", "devam-dugme", dir === "once" ? L("↑ Öncesi", "↑ Before") : L("Devamı ↓", "Continue ↓"));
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
  button.textContent = L("Yükleniyor…", "Loading…");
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

// S42: tarayıcının `dir="auto"`su ilk harfe bakar: Arapçayla başlayan Türkçe cümle ("غِشَاوَةٌ ise, Allah tarafından…")
// sağdan sola diziliyor, kelimelerin sırası karışıyordu. İçinde Latin harfi olan böyle metin soldan sağadır. Çoğu Arapça
// olan metin Risale'de de Türkçe cümledir ("سُبْحَانَ … de."), öbür kütüphanelerde ve cevapta tarayıcıya bırakılır.
function textDir(text, lib) {
  const first = text.match(/\p{L}/u);
  return first && AR_LETTER.test(first[0]) && /\p{Script=Latin}/u.test(text) && (lib === "risale" || !isArabic(text)) ? "ltr" : "auto";
}

function sentenceP(s, inner, lib, extra = "") {   // panelin cümlesi: kimliği ve kütüphanesiyle (tercüme bunları gönderir)
  // S13.20: İngilizce sayfada Türkçe cümle de (Risale, Elmalılı) çevrilir; Türkçe sayfada yalnız Arapça
  const tr = s.id && lib && lib !== "kuran" && (s.text || "").trim() && (EN || isArabic(s.text || "")) ? ` data-id="${esc(s.id)}" data-lib="${esc(lib)}"` : "";
  const sid = s.id && !String(s.id).includes("#") ? ` data-sid="${esc(s.id)}"` : "";    // "devamını oku"nun çapası
  const quran = lib === "kuran" ? " kuran" : "";                                      // B9: Kur'ân'ın yazı tipi
  return `<p class="cumle${extra}${quran}" dir="${textDir(s.text || "", lib)}"${tr}${sid}>${inner}</p>`;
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
  if (trSelected().length) return { list: chosen.slice(0, TR_MAX), label: L(`Seçtiğiniz yerin Türkçesi (${Math.min(chosen.length, TR_MAX)} cümle)`, `Translate your selection (${Math.min(chosen.length, TR_MAX)} sentences)`), chosen: true };
  const open = trAll().filter((p) => !trDone(p));
  if (!open.length) return { list: [], label: "" };
  const marked = open.filter((p) => p.querySelector("mark"));
  if (marked.length) return { list: marked.slice(0, TR_MAX), label: marked.length === 1 ? L("Vurgulu cümlenin Türkçesi", "Translate the highlighted sentence")
    : L(`Vurgulu yerin Türkçesi (${Math.min(marked.length, TR_MAX)} cümle)`, `Translate the highlighted passage (${Math.min(marked.length, TR_MAX)} sentences)`) };
  return { list: [], label: L("Çevirmek için bir yer seçin", "Select a passage to translate"), ask: true };
}

function trLabel() {
  const button = $("tercume-dugme");
  if (!button || button.disabled) return;
  const t = trTargets();
  button.textContent = t.label || L("Hepsi çevrildi", "All translated");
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
  box.append(tx("span", "tercume-etiket", `${label || L("Yapay zekâ tercümesi", "AI translation")}:`), document.createTextNode(" " + text));
  after.after(box);
  if (!els.dbody.querySelector(".tercume-not")) {
    els.dbody.append(tx("p", "small tercume-not", L("Yapay zekâ tercümesidir, yayımlanmış bir tercüme değildir. Müellife ve mütercimlere mal edilmez.", "This is an AI translation, not a published translation. It is not to be attributed to the author or the translators.")));
  }
}

function translationBar(published, ready) {
  if (!trAll().length && !published) return;
  const bar = tx("div", "tercume-cubuk");
  if (published) {
    const a = tx("button", "baglanti", L(`Yayımlanmış Türkçesi: ${published.ref}`, `Published Turkish translation: ${published.ref}`));
    a.type = "button";
    a.addEventListener("click", () => openPublished(published));
    bar.append(a);
  }
  if (trAll().length) {
    const button = tx("button", "tercume-dugme", L("Türkçesi", "Translate"));
    button.type = "button";
    button.id = "tercume-dugme";
    button.addEventListener("click", translateChosen);
    const hide = tx("button", "baglanti", L("Türkçesini gizle", "Hide the translation"));
    hide.type = "button";
    hide.id = "tercume-gizle";
    hide.addEventListener("click", hideTranslations);
    bar.append(button, hide);
    els.dbody.prepend(tx("p", "small metin-ipucu", L("Çevirmek istediğiniz yeri seçip “Türkçesi”ne basın. Tercümeyi yapay zekâ yapar.", "Select the passage you want and press “Translate”. The translation is made by AI.")));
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
  button.textContent = L("Çevriliyor…", "Translating…");
  try {
    const data = await api("tercume", { lib, ids: list.filter((p) => p.dataset.lib === lib).map((p) => p.dataset.id) });
    setTrOn(true);                       // bir kez çevirten okuyucuya Türkçe açık kalır
    const byId = Object.fromEntries((data.translations || []).map((x) => [x.id, x.text]));
    for (const p of trAll()) if (p.dataset.id in byId) trPut(p, byId[p.dataset.id], data.label);
    if (data.partial) bar.append(tx("p", "small kismi", L("Seçilen yer uzun olduğu için ilk cümleleri çevrildi, devamı için düğmeye yeniden basın.", "The selection is long, so its first sentences were translated. Press the button again for the rest.")));
    getSelection()?.removeAllRanges();
    const first = els.dbody.querySelector(`p.cumle[data-id="${CSS.escape(list[0].dataset.id)}"]`);
    first?.nextElementSibling?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  } catch (e) {
    const err = tx("p", "hata small", e.message);
    if (GUEST && /Hesap açarak|open an account/i.test(e.message)) {
      const a = tx("a", "", L(" Hesap açın", " Open an account"));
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
  els.dbody.innerHTML = `<p class="small">${L("Yükleniyor…", "Loading…")}</p>`; els.dtools.replaceChildren();
  els.sideText.scrollTop = 0;
  try {
    panelReload = () => openPublished(pub);
    const data = await api(`metin?id=${encodeURIComponent(pub.id)}${lgParam()}`);
    if (data.section_ref) els.dpath.textContent = data.section_ref;
    els.dbody.innerHTML = (data.sentences || []).map((s) => `<p class="cumle" dir="auto">${esc(s.text)}</p>`).join("")
      + `<p class="small">${L("Bölümün başı gösterildi. Mütercimin tercümesidir.", "The beginning of the section is shown. This is the translator's published translation.")}</p>`;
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
  e.clipboardData.setData("text/plain", `${sel.toString()}\n\n${L("(Türkçesi yapay zekâ tercümesidir, yayımlanmış bir tercüme değildir. Âyinedâr)", "(The translation is an AI translation, not a published translation. Âyinedâr)")}`);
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
  const button = tx("button", "baglanti", lgOn() ? L("Lügat: açık", "Dictionary: on") : L("Lügat: kapalı", "Dictionary: off"));
  button.type = "button";
  button.addEventListener("click", () => {
    try { localStorage.setItem(LG_KEY, lgOn() ? "0" : "1"); } catch { /* yok */ }
    lugatClose();
    if (panelReload) panelReload();
  });
  bar.append(button);
  els.dtools.append(bar);
  if (lgOn()) els.dbody.prepend(tx("p", "small metin-ipucu", L("Eski bir kelimeye dokununca lügattaki anlamı çıkar.", "Tap an old word to see its meaning in the (Turkish) dictionary.")));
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
  close.setAttribute("aria-label", L("Kapat", "Close"));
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
    if (how === "stem") head.append(tx("span", "small", L(` (metinde «${text.slice(toks[f.s0].a, toks[f.s0 + f.len - 1].b)}»)`, ` (in the text «${text.slice(toks[f.s0].a, toks[f.s0 + f.len - 1].b)}»)`)));
    box.append(head, tx("div", "lugat-anlam", meaning));
  }
  if (!rows) return;
  box.append(tx("div", "lugat-kaynak", `${(g.kaynak && g.kaynak.ad) || L("risaleoku.com lügatı", "risaleoku.com dictionary")} · ${L("nâşirin lügatıdır, metnin parçası değildir", "the publisher's dictionary, not part of the text")}`
    + (rows > 6 ? L(` · ${rows - 6} madde daha`, ` · ${rows - 6} more entries`) : "")));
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
  tourButton.disabled = on;
  renderLive();
}

// B13: cevap sunucuda sayfadan bağımsız sürer. Bağlantı koparsa sayfa kaldığı olaydan yeniden bağlanır
// (`api/sor/devam?from=N`); sayfa kapanıp yeniden açılınca süren ya da bitip ulaşmamış cevabı alır (`resumePending`).
// Cevabın tamamı gelince sunucuya bildirilir (`gotAnswer`), o zamana kadar bellekte bekler (S30.5: arkaya geçen
// telefonun bağlantısına yazılan cevap ulaşmadan siliniyordu). Sayfa arkadayken deneme harcanmaz (`waitFront`).
const gotAnswer = (id) => {
  if (id) fetch(`${P}api/sor/alindi`, { method: "POST", credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...DIL }, body: JSON.stringify({ id }) }).catch(() => {});
};
const waitFront = (ms) => new Promise((ok) => {    // önde `ms` bekler, arkada öne gelmeyi; öne gelince hemen döner
  const end = () => { clearTimeout(timer); document.removeEventListener("visibilitychange", shown); ok(); };
  const shown = () => { if (!document.hidden) end(); };
  const timer = setTimeout(() => { if (!document.hidden) end(); }, ms);
  document.addEventListener("visibilitychange", shown);
});
const LONG_AWAY = 20000;                 // bu kadar arkada kalan sayfanın bağlantısı ölü sayılır, yenisi açılır
// `resume`: sunucunun `job` bilgisi (soru, kapsam, kütüphaneler); verilirse soru yeniden gönderilmez.
// `place`: sorudaki rastgele yerin kimliği (S38).
async function ask(question, resume = null, place = null) {
  if (busy || !question.trim()) return;
  toggleOptions(false);
  els.empty.hidden = true;
  const owner = cur;                     // cevap bu konuşmaya yazılır
  const turn = resume ? { q: question.trim(), mode: resume.mode || "serbest", libraries: resume.libraries || [] }
    : { q: question.trim(), mode: state.risaleOnly ? RISALE_ONLY : "serbest", libraries: state.risaleOnly ? [] : [...state.libraries],
        risale_off: risaleClosed() || undefined };
  if (resume ? resume.place : place) turn.place = resume ? resume.place : place;
  const box = renderTurn(turn);
  box.classList.add("yeni");             // S39: soru en üste gelebilsin diye tur en az ekran boyu kadardır
  els.list.append(box);
  const mine = live = { owner, turn, box, kept: !!owner.id || state.keep, finished: false, failed: true,
    redraw: () => { provDirty = prov.length > 0; paint(); } };
  setBusy(true);
  renderHistory();
  const answer = box.querySelector(".cevap");
  const status = el("div", "durum", resume ? L("Cevap alınıyor…", "Receiving the answer…") : L("Soru gönderiliyor…", "Sending the question…"));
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
    wrap.append(el("h4", "", L("Kaynaklar", "Sources")));
    wrap.append(el("p", "kaynak-adi", L("Cevap bitince denetlenip kesinleşir.", "When the answer is complete it is checked and finalised.")));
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
  if (turn.place) body.place = turn.place;
  if (!state.short) body.length = DETAILED;                            // S13.19.6: gelmezse özlü cevap
  if (state.models.length) body.model = state.model;                   // A7: yalnız izinli hesapta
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
      // S13.23.3: konuşmanın açtığı kütüphane yalnız bu konuşmada açıktır; okuyucunun seçimi (Ayarlar)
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
      if (data.mode) turn.mode = data.mode;
      if (data.conversation) {
        turn.n = data.n;
        if (!owner.id) {
          owner.id = data.conversation;
          const at = placeParts(turn.q);
          owner.title = data.title || owner.title || (at ? at.address.replace(/ \([^()]*\)$/, "") : turn.q).replace(/\s+/g, " ").slice(0, 80);
        }
      } else {
        turn.a = data.raw;               // geçici konuşma: sonraki soruda geçmiş olarak gider
        turn.r = data.reads;             // ve çağrılan araçlar (S13.4 (c))
        turn.seal = data.seal; turn.sig = data.sig;    // S13.19.1: sunucunun imzası (paylaşırken olduğu gibi geri gider)
      }
      owner.turns.push(turn);
      renderLibraries();
      if (typeof data.remaining === "number") { state.remaining = data.remaining; state.questions = data.questions; }
      renderQuota();
      mine.failed = false;
      saveLocal(owner);
      if (owner !== cur) { if (owner.id) refreshHistory(); return; }   // S40: başka konuşma açık, dönünce çizilir
      numberSources();
      const fresh = renderTurn(turn);
      fresh._index = owner.turns.length - 1;
      fresh.classList.add("yeni");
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
  let job = null, reader = null, hiddenAt = 0, arrived = false;
  const away = () => {
    if (document.hidden) hiddenAt = Date.now();
    else if (hiddenAt && Date.now() - hiddenAt > LONG_AWAY && reader) reader.cancel().catch(() => {});
  };
  document.addEventListener("visibilitychange", away);
  const read = async (r) => {            // akışı okur; bağlantı koparsa hata atar
    job = r.headers.get("X-Cevap") || job;
    reader = r.body.getReader();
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
        if (event === "done" || event === "error") arrived = true;
        try { handle(event, JSON.parse(data || "{}")); } catch { /* bozuk parça */ }
      }
    }
  };
  const lost = L("Cevap yarıda kaldı ve alınamadı. Hakkınız düşmedi, soruyu yeniden sorabilirsiniz.", "The answer stopped halfway and could not be received. It was not counted; you can ask the question again.");

  try {
    if (!resume) {
      const r = await fetch(`${P}api/sor`, {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json", ...DIL },
        body: JSON.stringify(body),
      });
      if (r.status === 401) { location.href = `${P}giris?next=${encodeURIComponent(P)}`; return; }
      if (!r.ok || !r.body) {
        let msg = L("Soru gönderilemedi.", "The question could not be sent."), signup = false;
        try { const d = await r.json(); msg = d.error || msg; signup = !!d.signup; } catch { /* yok */ }
        if (signup) {                                // S17.2, S28.8: hesap açmaya çağrı, cevabın yerinde
          finished = true;
          status.remove();
          box.append(limitNotice(msg));
          return;
        }
        handle("error", { message: msg });
        return;
      }
      try { await read(r); } catch { /* bağlantı koptu: aşağıda yeniden bağlanılır */ }
    }
    // cevap bitmeden akış kesildiyse (ya da sayfa yeniden açıldıysa) sunucudaki işe yeniden bağlan
    // ilk deneme hemen ve okuyucuya söylenmeden (arkadan dönen telefonda çoğu ilkinde bağlanır)
    for (let attempt = 0; !finished && attempt < 7; attempt++) {
      if (attempt) {
        status.textContent = L("Bağlantı koptu, cevap yeniden alınıyor…", "The connection dropped; receiving the answer again…"); status.hidden = false;
      }
      if (attempt || !resume) await waitFront(attempt ? 1000 * 2 ** Math.min(attempt - 1, 4) : 300);
      let r;
      try { r = await fetch(`${P}api/sor/devam?from=${received}`, { credentials: "same-origin", headers: DIL }); }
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
    document.removeEventListener("visibilitychange", away);
    if (arrived) gotAnswer(job);
    mine.finished = true;
    if (owner === cur) live = null;
    setBusy(false);
    renderHistory();
    if (owner === cur) focusInput();
  }
}

// B13: sayfa açılınca sunucuda süren ya da bitip bu sayfaya ulaşmamış cevap varsa onu göster
async function resumePending() {
  let meta;
  try {
    const r = await fetch(`${P}api/sor/devam?peek=1`, { credentials: "same-origin", headers: DIL });
    if (r.status !== 200) return;
    meta = await r.json();
  } catch { return; }
  if (meta.conversation && meta.finished) {
    // cevap konuşmaya yazıldı: konuşmayı aç, alındığını bildir (sunucu bellekten siler)
    if (!cur || cur.id !== meta.conversation) await openConversation(meta.conversation, { push: true });
    gotAnswer(meta.id);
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
$("ornek-soru").addEventListener("click", () => { if (!busy) { track("ornek-soru"); ask(sampleQuestion()); } });
$("rastgele-yer").addEventListener("click", () => randomPlace($("baslat-durum")));
els.fresh.addEventListener("click", newConversation);

// ------------------------------------------------------------ örnek konuşma ve rehber (S13.23.6)

// Kullanıcının kararı (2026-11-27): ilk girişte kısa bir tanıtım; önceden hazırlanmış bir soru ve cevap üzerinde
// kaynağa dokunup metni okumayı gösterir. Cevap sistemin gerçek cevabıdır (`sohbet ornek`), kısaltılmaz ve düzeltilmez;
// konuşma listesinin başında hep durur, salt okunurdur (soru sorulunca yeni konuşma açılır, geri bildirim yok).
// Rehber kendiliğinden açılmaz (S13.23.7, kullanıcının kararı 2026-11-28): üst şeritte Kaynaklar'ın yanında "Nasıl
// kullanılır?" düğmesi durur (2026-12-14), rehber ona dokununca başlar. Rehber bitince ya da geçilince görüldüğü hesapta
// (hesapsızsa tarayıcıda) tutulur ve düğme kalkar.
// Ayarlar › Belgeler'den ve `#tanitim` ile rehber doğrudan açılır.
// S14.5: genel sayfanın örneği "Kişi imanını nasıl arttırır?" sorusuna bütün kütüphanelerle verilen gerçek cevap
// S13.20: örnek konuşma sayfanın dilindedir; o dilde dosya yoksa (`data-ornek="0"`) örnek ve rehber gösterilmez
const HAS_EXAMPLE = document.body.dataset.ornek !== "0";
const EXAMPLE_TITLE = document.body.dataset.ornekBaslik || (GENEL ? "Kişi imanını nasıl arttırır?" : "İmanımı nasıl arttırabilirim?");
const EXAMPLE_FILE = (GENEL ? "ornek-konusma-genel" : "ornek-konusma") + (EN ? "-en" : "") + ".json";
let exampleData = null;
async function openExample({ push = true } = {}) {
  if (!HAS_EXAMPLE) return;
  if (!docked.left.matches) closeDrawers();
  try {
    if (!exampleData) {
      const r = await fetch(`${P}static/${EXAMPLE_FILE}?v=${document.body.dataset.v}`, { credentials: "same-origin" });
      exampleData = await r.json();
    }
  } catch { return; }
  cur = { id: null, example: true, title: L("Örnek konuşma", "Example conversation"), turns: exampleData.turns.map((x) => ({ ...x, example: true })) };
  if (push && location.hash !== "#ornek") history.pushState(null, "", "#ornek");
  showList();
  renderAll();
  els.list.firstElementChild?.scrollIntoView({ block: "start" });
}

const TOUR = [
  { target: () => els.list.querySelector(".cevap blockquote"), title: L("Örnek bir konuşma", "An example conversation"),
    text: GENEL ? L("Bu, sayfanın gerçek bir cevabı. Cevaplar kaynaklardan alıntılarla gelir, alıntılar eserdeki sözleriyle, olduğu gibi verilir.",
      "This is a real answer from the page. Answers come with quotations from the sources, given exactly in the words of the works.")
      : L("Bu, sayfanın gerçek bir cevabı. Cevaplar Risale-i Nur'dan alıntılarla gelir, alıntılar eserdeki sözleriyle, olduğu gibi verilir.",
      "This is a real answer from the page. Answers come with quotations from the Risale-i Nur, given exactly in the words of the works.") },
  { target: () => els.list.querySelector(".cevap .ref"), title: L("Her alıntının bir numarası var", "Every quotation has a number"),
    text: L("Alıntının ardındaki numara, onun eserdeki yeridir. Numaraya ya da alıntıya dokununca o yer açılır.",
      "The number after a quotation is its place in the work. Tap the number or the quotation to open that place."),
    after: () => els.list.querySelector(".cevap .ref")?.click() },
  { target: () => els.side, title: L("Metni bağlamıyla okuyun", "Read the text in its context"),
    text: L("Kaynaklar panelinde alıntının geçtiği bölüm açılır: üstte eserdeki yeri, alıntılanan cümleler koyu yazılı. Önünü ve ardını buradan okuyabilirsiniz. Eski bir kelimeye dokununca lügattaki anlamı çıkar.",
      "The Sources panel opens the section the quotation comes from: its place in the work at the top, the quoted sentences in bold. You can read what comes before and after here.") },
  // S21: Arapça kaynağın Türkçesi (kullanıcının kararı, 2026-11-30: rehbere girsin)
  { target: () => els.side, title: L("Arapça metnin Türkçesi", "Translating the sources"),
    text: L("Kaynak Arapçaysa (tefsirler, hadis kitapları, klasik eserler) panelin üstünde “Türkçesi” düğmesi çıkar. Metinden bir yer seçerseniz yalnız orası çevrilir. Bir kez çevirtince Türkçe açık kalır, “Türkçesini gizle” ile kapanır. Tercümeyi yapay zekâ yapar, yayımlanmış bir tercüme değildir, her cümlenin altında öyle yazılıdır.",
      "A “Translate” button appears at the top of the panel for every source: the Turkish of the Risale-i Nur and the Arabic of the tafsirs, hadith collections and classical works. If you select a passage, only that is translated. Once you have asked for a translation it stays on; “Hide the translation” turns it off. The translation is made by AI, not a published translation, and says so under every sentence."),
    after: () => { showList(); if (!docked.right.matches) closeDrawers(); } },
  { target: () => ($("kutuphaneler").hidden ? els.settingsOpen : $("kutuphaneler")), title: L("Kütüphaneler ve ayarlar", "Libraries and settings"),
    text: GENEL ? L("Cevaplar açık kütüphanelerden gelir: önce Kur'ân ve hadis, sonra açıklayanlar. Yalnız Risale-i Nur'dan cevap isterseniz ya da kütüphaneleri kendiniz seçecekseniz bu düğmeye basın. Temayı ve yazı boyutunu Ayarlar'dan değiştirirsiniz. Örnek konuşma solda durur, bu rehberi Ayarlar › Belgeler'den yeniden açabilirsiniz.",
      "Answers come from the libraries that are on: first the Qur'an and hadith, then the works that explain them. For answers from the Risale-i Nur alone, or to choose the libraries yourself, press this button. You change the theme and the text size in Settings. The example conversation stays on the left; you can open this guide again from Settings › Documents.")
      : L("Cevaplar her zaman Risale-i Nur'a dayanır. Tefsir, Hadis ve Klasik eserleri, temayı ve yazı boyutunu Ayarlar'dan değiştirirsiniz. Örnek konuşma solda durur, bu rehberi Ayarlar › Belgeler'den yeniden açabilirsiniz.",
      "Answers always draw on the Risale-i Nur. You turn on Tafsir, Hadith and Classical works, and change the theme and text size, in Settings. The example conversation stays on the left; you can open this guide again from Settings › Documents.") },
];
let tourAt = -1;
let tourReturn = null;                   // S28.8: rehberden önce açık olan konuşma; rehber bitince ona dönülür
const tourBox = $("rehber"), tourLight = $("rehber-isik"), tourShade = $("rehber-perde");
async function startTour() {
  if (!HAS_EXAMPLE) return;
  if (busy) return;
  tourReturn = cur && !cur.example && cur.turns.length ? cur : null;
  await openExample({ push: location.hash !== "#ornek" });
  if (!cur.example) return;
  tourAt = 0;
  showTourStep();
}
function markTourSeen() {
  if (state.tourSeen) return;
  state.tourSeen = true;
  renderTourButton();
  if (GUEST) { try { localStorage.setItem(GUEST_TOUR, "1"); } catch { /* yok */ } return; }
  api("ayarlar", { tour_seen: true }).catch(() => {});
}
function endTour({ fresh = false } = {}) {
  tourAt = -1;
  tourBox.hidden = tourLight.hidden = tourShade.hidden = true;
  markTourSeen();
  if (location.hash === "#tanitim") history.replaceState(null, "", "#ornek");
  const back = tourReturn;
  tourReturn = null;
  if (back) {                            // S28.8: okuyucunun kendi konuşması (geçici olsa da) kaybolmaz
    if (back.id) { cur = { id: null, title: "", turns: [] }; openConversation(back.id); }
    else { cur = back; setHash(null); showList(); renderAll(); }
    return;
  }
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
  $("rehber-ileri").textContent = last ? L("Kendi sorumu soracağım", "I'll ask my own question") : L("İleri", "Next");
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
if (!HAS_EXAMPLE) $("rehber-yeniden").closest("li").hidden = true;

// Rehberin düğmesi (kullanıcının kararı, 2026-12-14): üst şeritte Kaynaklar'ın yanında, açılıştan itibaren, rehber
// görülene (sonuna varılana ya da geçilene) kadar durur; sonra Ayarlar › Belgeler'den açılır. Önceki kart ilk cevabın
// altında çıkıyordu (S28.8), oysa rehber ilk sorudan önce görünmeli.
const tourButton = $("rehber-ac");
function renderTourButton() { tourButton.hidden = !HAS_EXAMPLE || !!SHARED || state.tourSeen; }
tourButton.addEventListener("click", () => startTour());

// ------------------------------------------------------------ cevabın uzunluğu

// S13.19.6 (kullanıcının kararı, 2026-12-12): cevabın uzunluğu herkesin seçimi, varsayılan özlü (sunucu `length`
// gelmezse özlü cevap verir); "Ayrıntılı" bugünkü cevaptır. Seçim tarayıcıda hatırlanır.
const LENGTH_KEY = "sohbet_uzunluk", DETAILED = "ayrintili";

function renderLength() {
  const box = $("uzunluk");
  box.hidden = false;
  for (const b of box.querySelectorAll("button")) {
    b.setAttribute("aria-checked", String((b.dataset.uzunluk === DETAILED) !== state.short));
    b.onclick = () => {
      state.short = b.dataset.uzunluk !== DETAILED;
      try { localStorage.setItem(LENGTH_KEY, state.short ? "ozlu" : DETAILED); } catch { /* yalnız bu sayfada */ }
      renderLength();
    };
  }
  renderOptionsLabel();
}

// ------------------------------------------------------------ cevabı yazan model (A7)

// Yalnız izinli hesapta (`SOHBET_MODEL_SECEN`): sunucu `durum`da seçilebilen modelleri verir. Seçim tarayıcıda
// hatırlanır, her soruyla gider, cevabın altına model, süre ve yaklaşık maliyet yazılır.
const MODEL_KEY = "sohbet_model";

function modelName(id) {
  const m = state.models.find((x) => x.id === id);
  return m ? m.label : "";
}

function modelLine(turn) {
  const [base, setting] = String(turn.model).split("+");
  const parts = [modelName(base) || base, setting === "kisa" ? L("Özlü", "Concise") : L("Ayrıntılı", "Detailed")];
  if (typeof turn.seconds === "number") parts.push(`${Math.round(turn.seconds)} ${L("sn", "s")}`);
  if (typeof turn.cost === "number") parts.push(`${turn.cost.toFixed(4).replace(".", L(",", "."))} $`);
  return parts.join(" · ");
}

function renderModelChoice() {
  const sel = $("model-sec");
  sel.hidden = !state.models.length;
  sel.innerHTML = [...new Set(state.models.map((m) => m.group))].map((g) => `<optgroup label="${esc(g)}">${      // S32
    state.models.filter((m) => m.group === g).map((m) => `<option value="${esc(m.id)}">${esc(m.label)}</option>`).join("")}</optgroup>`).join("");
  sel.value = state.model;
  sel.onchange = () => {
    state.model = sel.value;
    try { localStorage.setItem(MODEL_KEY, state.model); } catch { /* yalnız bu sayfada */ }
    renderOptionsLabel();
  };
  renderOptionsLabel();
}

// ------------------------------------------------------------ açılış

async function start() {
  layout();
  placeComposer();
  renderLibraries();
  try { state.short = localStorage.getItem(LENGTH_KEY) !== DETAILED; } catch { state.short = true; }
  renderLength();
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
  renderTourButton();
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
  if (location.hash === "#tanitim") startTour();   // öneri üst şeritte (`renderTourButton`)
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
  else if (ios) note.textContent = L("Sohbeti ana ekranınıza ekleyip bir uygulama gibi açabilirsiniz: Safari'de alttaki "
    + "Paylaş düğmesine (kare ve yukarı ok), sonra \u201cAna Ekrana Ekle\u201dye dokunun.", "You can add the chat to your "
    + "home screen and open it like an app: in Safari tap the Share button (a square with an arrow), then \u201cAdd to Home Screen\u201d.");
  else note.textContent = L("Sohbeti ana ekranınıza ya da bilgisayarınıza uygulama olarak ekleyebilirsiniz: tarayıcının "
    + "menüsünden \u201cAna ekrana ekle\u201d ya da \u201cUygulamayı yükle\u201dyi seçin.", "You can add the chat to your "
    + "home screen or computer as an app: choose \u201cAdd to home screen\u201d or \u201cInstall app\u201d in the browser's menu.");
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
  if (q.has("k") || q.has("q") || q.has("dil")) {          // S13.20: dil çereze yazıldı, adreste kalmasın
    q.delete("k"); q.delete("q"); q.delete("dil");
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
  const where = /Instagram/i.test(ua) ? L("Instagram'ın", "Instagram") : /FBAN|FBAV|FB_IAB|FBIOS/.test(ua) ? L("Facebook'un", "Facebook")
    : L("bir uygulamanın", "an app");
  const android = /Android/i.test(ua);
  $("uygulama-ici-yazi").textContent = EN ? `This page was opened inside ${where}. Signing in with Google and adding to the `
    + "home screen may not work here. " + (android ? "You can open the page in your browser." : "Choose \u201cOpen in "
    + "browser\u201d or \u201cOpen in Safari\u201d from the \u22ef menu at the top right.")
    : `Bu sayfa ${where} içinde açıldı. Google ile giriş ve ana ekrana ekleme burada `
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
