// Ana sayfa: talimat kutusu (metni ayrı dosyadan okur, kopyalar) ve iki cevabın yazılıyormuş gibi karşılaştırması.
// Betik çalışmazsa sayfa yine okunur: talimatın bağlantısı durur, karşılaştırmada cevaplar baştan görünür.

// Kurulum bölümleri ana sayfadan platform sayfalarına taşındı (2026-11-05): eski bağlantılar (/#proje…) yeni yere gider.
{
  const tr = { claude: "/claude.html", kurulum: "/claude.html#kurulum", proje: "/claude.html#proje",
    chatgpt: "/chatgpt.html", "chatgpt-kurulum": "/chatgpt.html#kurulum", "chatgpt-proje": "/chatgpt.html#proje",
    sinama: "/claude.html#sinama", "kurulum-sorunlari": "/claude.html#kurulum-sorunlari" };
  const en = { claude: "/en/claude.html", setup: "/en/claude.html#setup", project: "/en/claude.html#project",
    chatgpt: "/en/chatgpt.html", "chatgpt-setup": "/en/chatgpt.html#setup", "chatgpt-project": "/en/chatgpt.html#project",
    check: "/en/claude.html#check", "setup-problems": "/en/claude.html#setup-problems" };
  const map = { "/": tr, "/index.html": tr, "/en/": en, "/en/index.html": en }[location.pathname];
  const target = map && map[location.hash.slice(1)];
  if (target) location.replace(target);
}

// Görünüm: tarayıcının ayarına uyar; düğme öbürünü seçer ve hatırlanır (sayfa başındaki satır, çizimden önce uygular).
for (const button of document.querySelectorAll("[data-theme-toggle]")) {
  button.addEventListener("click", () => {
    const root = document.documentElement;
    const current = root.dataset.theme || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
    const next = current === "light" ? "dark" : "light";
    root.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch {}
  });
}

// Talimat: <div class="copybox" data-src="/talimat.md"> içine metni yükler, düğme panoya kopyalar.
for (const box of document.querySelectorAll(".copybox[data-src]")) {
  const pre = box.querySelector("pre");
  const button = box.querySelector("button");
  fetch(box.dataset.src)
    .then((r) => (r.ok ? r.text() : Promise.reject(r.status)))
    .then((text) => {
      pre.textContent = text.trim();
      button.hidden = false;
    })
    .catch(() => {});
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent);
    } catch {
      const range = document.createRange();
      range.selectNodeContents(pre);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      document.execCommand("copy");
    }
    const label = button.textContent;
    button.textContent = button.dataset.done;
    setTimeout(() => (button.textContent = label), 1800);
  });
}

// Kısa değerler: <button data-copy="…"> değeri panoya kopyalar (ChatGPT'de ad ve adres elle yazılır).
for (const button of document.querySelectorAll("button[data-copy]")) {
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(button.dataset.copy);
    } catch {
      return;
    }
    const label = button.textContent;
    button.textContent = button.dataset.done;
    setTimeout(() => (button.textContent = label), 1800);
  });
}

// Karşılaştırma: iki cevap aynı anda yazılır; sağda önce araç adımları sırayla tamamlanır.
const WORDS_PER_SECOND = 40;
const STEP_MS = 650;
const BLOCKS = "p, li, ul, ol, blockquote, h3, h4, pre, table, hr";

const cmp = document.querySelector("[data-cmp]");
if (cmp) setupCompare(cmp);

function setupCompare(root) {
  const panels = [...root.querySelectorAll(".cmp-panel")];
  const tabs = [...root.querySelectorAll(".cmp-tabs button")];
  let userPicked = false;

  function show(side) {
    for (const p of panels) p.classList.toggle("active", p.dataset.side === side);
    for (const t of tabs) t.setAttribute("aria-selected", t.dataset.side === side);
  }
  for (const t of tabs)
    t.addEventListener("click", () => {
      userPicked = true;
      show(t.dataset.side);
    });
  show("off");

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    root.classList.add("done");
    return;
  }

  // Her kelime bir <span class="w">; blok, ilk kelimesi görünene kadar yer kaplamaz.
  const tracks = panels.map((panel) => {
    const answer = panel.querySelector(".answer");
    const words = [];
    const walker = document.createTreeWalker(answer, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      if (!node.textContent.trim()) continue;
      const frag = document.createDocumentFragment();
      for (const part of node.textContent.split(/(\s+)/)) {
        if (!part) continue;
        if (/^\s+$/.test(part)) frag.append(part);
        else {
          const span = document.createElement("span");
          span.className = "w";
          span.textContent = part;
          frag.append(span);
          words.push(span);
        }
      }
      node.replaceWith(frag);
    }
    return {
      panel,
      body: panel.querySelector(".cmp-body"),
      answer,
      words,
      steps: [...panel.querySelectorAll(".tool-steps li")],
    };
  });

  let frame = 0;
  let timers = [];

  function reset() {
    cancelAnimationFrame(frame);
    timers.forEach(clearTimeout);
    timers = [];
    root.classList.remove("done");
    root.classList.add("playing");
    for (const t of tracks) {
      t.body.scrollTop = 0;
      for (const el of t.answer.querySelectorAll(BLOCKS)) el.classList.add("pending");
      t.answer.classList.add("pending");
      for (const w of t.words) w.classList.remove("on");
      for (const s of t.steps) {
        s.classList.add("pending");
        s.classList.remove("run");
      }
    }
  }

  function play() {
    reset();
    const starts = tracks.map((t) => {
      // Araç adımları sırayla dönüp tamamlanır; cevap en son adımdan sonra başlar.
      t.steps.forEach((s, i) => {
        timers.push(setTimeout(() => s.classList.remove("pending"), 400 + i * STEP_MS));
        timers.push(setTimeout(() => s.classList.add("run"), 400 + i * STEP_MS));
        timers.push(setTimeout(() => s.classList.remove("run"), 400 + (i + 1) * STEP_MS));
      });
      return 700 + t.steps.length * STEP_MS;
    });
    const t0 = performance.now();
    const shown = tracks.map(() => 0);
    const finished = tracks.map(() => false);

    function tick(now) {
      tracks.forEach((t, i) => {
        if (finished[i]) return;
        const elapsed = now - t0 - starts[i];
        if (elapsed < 0) return;
        t.answer.classList.remove("pending");
        const target = Math.min(t.words.length, Math.floor((elapsed / 1000) * WORDS_PER_SECOND));
        for (; shown[i] < target; shown[i]++) {
          const w = t.words[shown[i]];
          w.classList.add("on");
          for (let el = w.parentElement; el && el !== t.answer; el = el.parentElement) el.classList.remove("pending");
        }
        t.body.scrollTop = t.body.scrollHeight;
        if (shown[i] >= t.words.length) {
          finished[i] = true;
          // Bağlayıcısız cevap önce biter: kullanıcı sekme seçmediyse telefonda öbür cevaba geçilir.
          if (t.panel.dataset.side === "off" && !userPicked) show("on");
        }
      });
      if (finished.every(Boolean)) {
        root.classList.remove("playing");
        root.classList.add("done");
        for (const t of tracks) t.body.scrollTop = 0;
      } else frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }

  root.querySelector("[data-replay]").addEventListener("click", () => {
    userPicked = false;
    show("off");
    play();
  });

  // Bölüm ekrana girince bir kez başlar; o zamana kadar cevaplar gizli bekler.
  reset();
  const observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        observer.disconnect();
        play();
      }
    },
    { threshold: 0.3 },
  );
  observer.observe(root);
}

// S17.1: ziyaret sayacı, yalnız çatıda (ayinedar.org). Aynı alan adına sayfanın yolu gider; çerez yok, kişi yok.
// Sunucu gün ve sayfa başına sayar (src/risale_mcp/sayac.py); gizlilik sayfası anlatır.
if (location.hostname === "ayinedar.org" && navigator.sendBeacon) {
  try { navigator.sendBeacon("/sayac", location.pathname); } catch (e) { /* sayılmaz */ }
}

// S28.7 çerçeve: telefonda menü, kaydırınca üst bölümün çizgisi, yan sütunda okunan bölüm.
{
  const menu = document.getElementById("menu");
  const button = document.querySelector("[data-menu]");
  if (menu && button) {
    button.addEventListener("click", () => button.setAttribute("aria-expanded", menu.classList.toggle("acik")));
    menu.addEventListener("click", (e) => { if (e.target.closest("a")) { menu.classList.remove("acik"); button.setAttribute("aria-expanded", "false"); } });
  }
  const top = document.getElementById("ust");
  if (top) {
    const scrolled = () => top.classList.toggle("kaydi", scrollY > 8);
    addEventListener("scroll", scrolled, { passive: true });
    scrolled();
  }
  const links = [...document.querySelectorAll(".yan a[href^='#']")];
  const targets = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  if (links.length && targets.every(Boolean)) {
    const mark = () => {
      let current = 0;
      targets.forEach((t, i) => { if (t.getBoundingClientRect().top < 140) current = i; });
      links.forEach((a, i) => a.classList.toggle("etkin", i === current));
    };
    addEventListener("scroll", mark, { passive: true });
    mark();
  }
}

// S28.7 ana sayfa (G): sayıların sayılması, canlanan logo, katlanmış cevap, baştaki pencerede sohbetin canlanması.
// Hareket azaltılmışsa hepsi olduğu gibi durur (cevap ve okuma adımları zaten sayfada, kısaltılmadan).
{
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const once = (el, fn, threshold = 0.35) => {
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); } }, { threshold });
    io.observe(el);
  };
  for (const svg of document.querySelectorAll(".canli")) once(svg, () => svg.classList.add("basla"), 0.4);
  for (const b of document.querySelectorAll("[data-tamami]")) b.addEventListener("click", () => b.closest(".ornek").classList.remove("kapali"));
  if (!still) {
    for (const el of document.querySelectorAll(".ana .stat b")) {
      const target = parseInt(el.textContent, 10);
      if (!target || el.getBoundingClientRect().top < innerHeight) continue;   // ilk ekranda olan olduğu gibi kalır
      once(el, () => {
        const start = performance.now();
        const step = (t) => { const p = Math.min(1, (t - start) / 900); el.textContent = Math.round(target * (1 - (1 - p) ** 3)); if (p < 1) requestAnimationFrame(step); };
        requestAnimationFrame(step);
      });
    }
    const flow = document.querySelector("[data-akis]");
    if (flow) {
      const question = flow.querySelector("[data-soru]");
      const parts = [...flow.querySelectorAll(".adimlar > li, .answer > *")];
      const text = question.textContent;
      let manual = false;
      for (const ev of ["wheel", "touchmove", "keydown"]) flow.addEventListener(ev, () => { manual = true; }, { passive: true });
      question.textContent = ""; question.classList.add("yaziyor");
      for (const el of parts) el.classList.add("bekle");
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      const show = (el) => {
        el.classList.remove("bekle"); el.classList.add("gel");
        if (!manual) flow.scrollTop = Math.max(0, el.offsetTop + el.offsetHeight - flow.clientHeight + 24);
      };
      once(flow, async () => {
        await wait(500);
        for (let i = 1; i <= text.length; i++) { question.textContent = text.slice(0, i); await wait(38); }
        question.classList.remove("yaziyor");
        for (const el of parts) { show(el); await wait(el.tagName === "LI" ? 380 : el.tagName === "OL" ? 900 : 330); }
      });
    }
  }
}
