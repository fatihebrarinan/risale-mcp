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
// S13.20: TR/EN düğmesi seçimi `dil` çerezine yazar; Türkçe sayfanın başındaki satır (`site-uret.py`
// `lang_redirect`) artık tarayıcının diline bakmaz. Seçilmemişse dil tarayıcıdan gelir (temadaki gibi). ayinedar.org
// altında çerez alan adının tamamındadır: sohbetle ortak (sohbetin Ayarlar › Dil'i aynı çereze yazar, `dil.py`).
const SHARED_DOMAIN = "ayinedar.org";
try { localStorage.removeItem("dil"); } catch (e) { /* yok */ }      // ilk sürüm seçimi burada tutuyordu
for (const link of document.querySelectorAll("a[hreflang]:not([rel])")) {
  link.addEventListener("click", () => {
    const host = location.hostname;
    const common = host === SHARED_DOMAIN || host.endsWith("." + SHARED_DOMAIN);
    document.cookie = `dil=${link.getAttribute("hreflang")}; Max-Age=31536000; Path=/; SameSite=Lax`
      + (common ? `; Domain=${SHARED_DOMAIN}` : "") + (location.protocol === "https:" ? "; Secure" : "");
  });
}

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

// S28.7 ana sayfa (G): sayıların sayılması, canlanan logo, katlanmış cevap. Örnek sohbetler kendiliğinden akmaz
// (S28.8, kullanıcının isteği): okuyucu kaydırdıkça cevabın parçaları belirir, bunu CSS yapar (animation-timeline).
// Hareket azaltılmışsa hepsi olduğu gibi durur (cevaplar zaten sayfada, kısaltılmadan).
{
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const once = (el, fn, threshold = 0.35) => {
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); fn(); } }, { threshold });
    io.observe(el);
  };
  for (const b of document.querySelectorAll("[data-tamami]")) b.addEventListener("click", () => b.closest(".ornek").classList.remove("kapali"));
  for (const svg of document.querySelectorAll(".canli")) once(svg, () => { svg.classList.add("basla"); if (!still) setTimeout(() => orbit(svg), 1700); }, 0.4);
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
  }

  // S28.8: kitaplar aynanın çevresinde döner, ayna durur. Resim döndürülmez: her kitap bulunduğu açıda logonun sabit
  // açılı kalemiyle yeniden çizilir, kalınlığı ve kapak yazısı yönüne göre değişir. Formül site-uret.py book_path()
  // (text_fade=True) ile aynıdır; açı ve boy data-a, data-r, kalem data-kalem'de.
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
    const period = 60000;                    // bir tur bir dakika
    let shown = true, last = null, turn = 0;
    new IntersectionObserver((es) => { shown = es.some((e) => e.isIntersecting); }).observe(svg);
    const tick = (t) => {
      if (shown && last !== null) {
        turn += (Math.min(t - last, 100) / period) * 2 * Math.PI;
        for (const b of books) draw(b, turn);
      }
      last = t;
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
    svg.orbitDraw = (x) => { turn = x; for (const b of books) draw(b, x); };   // denetim için: orbitDraw(0) duran logoyu çizer
  }
}
