import { api } from "./api.js";
import { NOTES } from "./notas.js";

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const fmt = (n) => n.toLocaleString("es-ES", { useGrouping: "always" });
const pct = (a, b) => (b ? (100 * a) / b : 0).toLocaleString("es-ES", { maximumFractionDigits: 2 }) + " %";
const plural = (n, one, many) => `${fmt(n)} ${n === 1 ? one : many}`;
const fold = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const main = $("#main");

let cat;            // catálogo: cards, rarities, fields, types, rules
let byId;           // id -> carta
let me = null;      // jugador con sesión iniciada, o null
let owned = new Map();
let viewing = null; // colección de otro jugador que se está mirando: { name, owned }
let dirty = false;  // la ficha ha cambiado la colección: al cerrarla se repinta la página

// ------------------------------------------------------------------ servidor

function setMe(data) {
  me = data;
  owned = new Map((data?.owned || []).map((o) => [o.id, o]));
  if (me) setPack(me.pack);
  drawHeader();
}
const refreshMe = async () => setMe(await api("me"));

function setPack(pack) {
  me.pack = pack;
  me.nextAt = pack.next === null ? null : Date.now() + pack.next * 1000;
}

let toastTimer;
function toast(text) {
  const box = $("#toast");
  box.textContent = text;
  box.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => box.classList.remove("on"), 3800);
}

// Ejecuta una acción con el botón bloqueado y muestra el error si falla.
async function busy(button, action) {
  if (button) button.disabled = true;
  try {
    return await action();
  } catch (e) {
    toast(e.message);
  } finally {
    if (button) button.disabled = false;
  }
}

// ------------------------------------------------------------------ cartas

// Nombres cortos de los campos para la cabecera de la carta.
const SHORT = { geo: "Geometría", ana: "Análisis", alg: "Álgebra", num: "Números", top: "Topología", com: "Combinatoria", pro: "Probabilidad", log: "Lógica", din: "Dinámica", apl: "Aplicada", anem: "ANEM" };

function cardHtml(card, { holo = false, count = 0, missing = false, tag = "button" } = {}) {
  const rarity = cat.rarities.find((r) => r.id === card.rarity).name;
  const art = card.credit && card.type === "matematicos" // retrato; las demás cartas, su dibujo
    ? `<span class="art tall photo"><img src="img/retratos/${card.id}.webp" alt="" loading="lazy"></span>`
    : `<span class="art ${card.tex ? "" : "tall"}"><img src="img/dibujos/${card.id}.webp" alt="" loading="lazy"></span>`;
  const attrs = tag === "button" ? `type="button" data-card="${card.id}" ${holo ? "data-holo" : ""}` : "";
  const size = card.name.length > 44 ? "longer" : card.name.length > 30 ? "long" : "";
  return `<${tag} class="card r-${card.rarity} ${holo ? "holo" : ""} ${missing ? "missing" : ""}" ${attrs}>
    <span class="face">
      <span class="strip"><span class="field">${holo ? "Holo" : SHORT[card.field] ?? "Todo"}</span><span class="pill">${rarity}</span></span>
      ${art}
      <span class="sheet"><span class="name ${size}">${esc(card.name)}</span><span class="meta">${esc(card.meta)}</span></span>
      ${card.tex ? `<span class="tex" data-tex="${card.id}"></span>` : ""}
      ${count > 1 ? `<span class="count">×${count}</span>` : ""}
      ${missing ? '<span hidden>No la tienes</span>' : ""}
    </span></${tag}>`;
}

const ownedCard = (o) => cardHtml(byId.get(o.id), { holo: o.h > 0, count: o.n + o.h });

// La fórmula se compone cuando la carta se acerca a la pantalla,
// unos pocos por fotograma para que la página no dé tirones.
const waiting = new Set();
const lazy = new IntersectionObserver((entries) => {
  if (!waiting.size) requestAnimationFrame(paintSome);
  for (const { isIntersecting, target } of entries) waiting[isIntersecting ? "add" : "delete"](target);
}, { rootMargin: "300px" });

function paintSome() {
  const end = performance.now() + 10;
  for (const el of waiting) {
    waiting.delete(el);
    lazy.unobserve(el);
    if (el.isConnected) paint(el);
    if (performance.now() > end) break;
  }
  if (waiting.size) requestAnimationFrame(paintSome);
}

function paint(el) {
  const inner = document.createElement("span");
  el.replaceChildren(inner);
  katex.render(byId.get(el.dataset.tex).tex, inner, { throwOnError: false });
  const fit = Math.min(1.15, (el.clientWidth * 0.9) / inner.offsetWidth, (el.clientHeight * 0.86) / inner.offsetHeight);
  inner.style.transform = `scale(${fit})`;
}
const activate = (root) => $$("[data-tex]", root).forEach((el) => lazy.observe(el));

function show(html, title) {
  main.innerHTML = html;
  document.title = title ? `${title} | GachaMath` : "GachaMath";
  activate(main);
}

document.addEventListener("pointermove", (e) => {
  const card = e.target.closest?.(".holo, .pack");
  if (!card) return;
  const box = card.getBoundingClientRect(), x = (e.clientX - box.left) / box.width, y = (e.clientY - box.top) / box.height;
  card.style.setProperty("--mx", `${x * 100}%`);
  card.style.setProperty("--my", `${y * 100}%`);
  card.style.setProperty("--x", x.toFixed(3));
  card.style.setProperty("--y", y.toFixed(3));
});

// Párrafos de la explicación larga; las fórmulas vienen entre \( y \).
function drawStory(box, detail) {
  box.innerHTML = detail.text.split("\n").map((p) => `<p>${p.split(/(\\\(.*?\\\))/).map((part, i) =>
    (i % 2 ? `<span data-math="${esc(part.slice(2, -2))}"></span>` : esc(part))).join("")}</p>`).join("")
    + (detail.source ? `<p class="credit">Texto adaptado de <a href="${esc(detail.source)}" target="_blank" rel="noopener">«${esc(detail.title)}», en Wikipedia</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">CC BY-SA 4.0</a>). Ahí puedes seguir leyendo.</p>` : "");
  $$("[data-math]", box).forEach((el) => {
    const alone = el.parentElement.textContent.trim() === "" && el.parentElement.children.length === 1;
    katex.render(el.dataset.math, el, { throwOnError: false, displayMode: alone });
  });
}

// Botón de cerrar que se queda arriba aunque se baje por la ventana.
const closeBar = '<div class="closebar"><button class="x" type="button" data-close aria-label="Cerrar">×</button></div>';

// Cada ventana abierta deja un paso en el historial: el botón «atrás» del móvil la cierra.
let skipPop = false;
function openModal(box) {
  if (box.open) return;
  box.showModal();
  history.pushState({ modal: box.id }, "");
}
$$("dialog").forEach((d) => d.addEventListener("close", () => {
  if (history.state?.modal === d.id) { skipPop = true; history.back(); }
}));
function onBack() {
  if (skipPop) { skipPop = false; return true; }
  const open = ["detail", "reveal", "streak", "news"].map((id) => $("#" + id)).find((d) => d.open);
  open?.close();
  return !!open;
}

const copies = (o) => (o ? [o.n && plural(o.n, "normal", "normales"), o.h && `${o.h} holo`].filter(Boolean).join(" y ") : "Ninguna");

function openDetail(id, holo) {
  const card = byId.get(id), mine = owned.get(id), box = $("#detail");
  const rarity = cat.rarities.find((r) => r.id === card.rarity);
  // En el perfil de otro jugador se ven sus copias, y además las tuyas.
  const other = viewing && viewing.name !== me?.name ? viewing : null;
  const cost = cat.rules.upgrade, canUpgrade = me && mine?.n > cost;
  box.innerHTML = `${closeBar}<div class="sheetview">
    ${cardHtml(card, { holo, tag: "div" })}
    <div>
      <h2>${esc(card.name)}</h2>
      ${card.tex ? '<div class="formula"></div>' : ""}
      <p class="desc">${esc(card.text)}</p>
      <dl class="facts">
        <dt>Rareza</dt><dd class="r-${card.rarity}"><span class="sw"></span>${rarity.name}</dd>
        <dt>Categoría</dt><dd>${cat.types[card.type]}</dd>
        <dt>Campo</dt><dd>${cat.fields[card.field] ?? "Todos"}</dd>
        ${card.groups?.length ? `<dt>En</dt><dd>${card.groups.map((g) => esc(cat.groups[g])).join(", ")}</dd>` : ""}
        <dt>Origen</dt><dd>${esc(card.meta)}</dd>
        <dt>Puntos</dt><dd>${fmt(rarity.points)} la primera copia</dd>
        ${other ? `<dt>Copias de ${esc(other.name)}</dt><dd>${copies(other.owned.get(id))}</dd>` : ""}
        ${me ? `<dt>Tus copias</dt><dd>${copies(mine)}</dd>` : ""}
      </dl>
      ${canUpgrade ? `<p class="upgrade"><button class="btn main small" id="upgrade">Mejorar a holo</button>
        <span class="mute">Cambia ${cost} de tus ${mine.n - 1} copias normales repetidas por una holo.</span></p>` : ""}
      ${card.credit ? `<p class="credit">${card.credit.sitio
        ? `${esc(card.credit.que || "Logotipo")}: ${esc(card.credit.autor)}, de <a href="${esc(card.credit.fuente)}" target="_blank" rel="noopener">${esc(card.credit.sitio)}</a>.`
        : `Imagen: ${esc(card.credit.autor)}, <a href="${esc(card.credit.fuente)}" target="_blank" rel="noopener">${esc(card.credit.licencia)}, Wikimedia Commons</a>.${card.type === "matematicos" ? " Recortada." : ""}`}</p>` : ""}
    </div>
    <div class="story"><h3>${card.type === "matematicos" ? "Su historia" : "En detalle"}</h3><div class="text"><p class="mute">Cargando la explicación…</p></div>
      <button class="btn" data-close>Cerrar</button></div></div>`;
  openModal(box);
  box.scrollTop = 0;
  const story = $(".story .text", box);
  api("card", { id }).then((d) => drawStory(story, d), (e) => { story.innerHTML = `<p class="mute">${esc(e.message)}</p>`; });
  if (card.tex) katex.render(card.tex, $(".formula", box), { throwOnError: false, displayMode: true });
  activate(box);
  $("#upgrade", box)?.addEventListener("click", (e) => busy(e.currentTarget, async () => {
    const o = await api("upgrade", { id });
    owned.set(id, { ...owned.get(id), n: o.n, h: o.h });
    dirty = true;
    toast(`${card.name} ya es holo.`);
    openDetail(id, true);
    refreshMe().catch(() => {});
  }));
}
$("#detail").addEventListener("close", () => {
  if (dirty) (dirty = false), route();
});

// ------------------------------------------------------------------ cabecera

const euclid = '<svg aria-hidden="true"><use href="#euclides"/></svg>';

function drawHeader() {
  const links = [["/", "Inicio"], ...(me ? [["/coleccion", "Colección"]] : []), ["/cartas", "Cartas"], ["/clasificacion", "Clasificación"],
    ...(me ? [["/intercambios", "Intercambios", me.incoming], ["/mercado", "Mercado"], ["/chat", "Chat", chatUnread()], ["/juegos", "Juegos"], ["/misiones", "Misiones", me.claimable]] : []), ["/notas", "Notas", unread()]];
  const path = where().pathname, here = (href) => (href === "/" ? path === "/" : path.startsWith(href));
  $("#top").innerHTML = `<div class="bar">
    <a class="logo" href="#/">${euclid}GachaMath</a>
    <nav aria-label="Principal">${links.map(([href, text, n]) =>
      `<a href="#${href}" ${here(href) ? 'aria-current="page"' : ""}>${text}${n === true ? `<span class="dot ping"><span class="sr">, hay ${href === "/chat" ? "mensajes" : "notas"} nuevos</span></span>` : n ? `<span class="dot">${n}</span>` : ""}</a>`).join("")}</nav>
    <div class="who">${me
      ? `<a class="packs num" href="#/" title="Sobres disponibles"><span id="nav-packs">${me.pack.packs}</span> / ${me.pack.max} sobres</a><a href="#/cuenta">${esc(me.name)}</a>`
      : '<a class="btn main small" href="#/entrar">Entrar</a>'}</div></div>`;
}

// ------------------------------------------------------------------ inicio

const RING = 2 * Math.PI * 84;
// Sobre de papel metalizado. Se dibuja dos veces, tapa y cuerpo, para poder rasgarlo.
const PACK_SHAPE = `M0 8 ${Array.from({ length: 20 }, (_, i) => `L${i * 10 + 5} 0 L${i * 10 + 10} 8`).join(" ")} Q196 145 200 282 ${Array.from({ length: 20 }, (_, i) => `L${195 - i * 10} 290 L${190 - i * 10} 282`).join(" ")} Q4 145 0 8Z`;
const stops = (list) => list.map(([at, color, alpha = 1]) => `<stop offset="${at}" stop-color="${color}" stop-opacity="${alpha}"/>`).join("");
const gradient = (id, dir, list) => `<linearGradient id="pk-${id}" ${dir}>${stops(list)}</linearGradient>`;
const DOWN = 'x1="0" y1="0" x2="0" y2="1"', TILT = 'x1="0" y1="0" x2="1" y2="1"';
const PACK_DEFS = `<defs>
  ${gradient("foil", "", [[0, "#0a1a3a"], [0.07, "#3d79c4"], [0.16, "#1c4585"], [0.36, "#2d66b0"], [0.52, "#5b9ae0"], [0.64, "#255aa3"], [0.84, "#163a73"], [0.94, "#3a73bb"], [1, "#081632"]])}
  ${gradient("gold", "", [[0, "#8a5a10"], [0.1, "#ffe9a8"], [0.26, "#d3972a"], [0.46, "#fff2c4"], [0.62, "#e2a636"], [0.82, "#a66d15"], [0.93, "#ffe09a"], [1, "#7c4f0c"]])}
  ${gradient("text", DOWN, [[0, "#fff6d6"], [0.5, "#ffd772"], [1, "#d9982a"]])}
  ${gradient("puff", DOWN, [[0.1, "#000614", 0.7], [0.2, "#000614", 0], [0.8, "#000614", 0], [0.9, "#000614", 0.7]])}
  ${gradient("panel", DOWN, [[0, "#1d3a6b"], [0.45, "#101f3e"], [1, "#0a142b"]])}
  ${gradient("red", TILT, [[0, "#ff8a6c"], [0.5, "#de4a32"], [1, "#962a1a"]])}
  ${gradient("blue", TILT, [[0, "#8fd0ff"], [0.5, "#3d8fd1"], [1, "#1d5a94"]])}
  ${gradient("yellow", TILT, [[0, "#fff0b0"], [0.5, "#f5b92e"], [1, "#b97a12"]])}
  ${gradient("sheen", "", [[0, "#fff", 0], [0.45, "#fff", 0.5], [0.55, "#fff", 0.5], [1, "#fff", 0]])}
  <pattern id="pk-ribs" width="5" height="40" patternUnits="userSpaceOnUse"><path fill="#fff" fill-opacity=".4" d="M0 0H1.6V40H0Z"/><path fill="#3d2400" fill-opacity=".45" d="M2.8 0H5V40H2.8Z"/></pattern>
  <radialGradient id="pk-glow"><stop offset="0" stop-color="#5c9be6" stop-opacity=".75"/><stop offset="1" stop-color="#5c9be6" stop-opacity="0"/></radialGradient>
  <filter id="pk-drop" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="4" stdDeviation="3" flood-color="#00040e" flood-opacity=".75"/></filter>
  <clipPath id="pk-shape"><path d="${PACK_SHAPE}"/></clipPath></defs>`;
const packSvg = (cls) => `<svg class="${cls}" viewBox="0 0 200 290" aria-hidden="true">${cls === "body" ? PACK_DEFS : ""}
  <g clip-path="url(#pk-shape)">
    <path fill="url(#pk-foil)" d="M0 0H200V290H0Z"/>
    <path fill="#fff" fill-opacity=".13" d="M0 34 46 34 12 92ZM200 34 168 34 190 74ZM84 34 112 34 101 45ZM0 256 34 256 9 206ZM200 256 150 256 191 196Z"/>
    <path fill="#000614" fill-opacity=".22" d="M46 34 84 34 60 46ZM112 34 168 34 138 45ZM34 256 96 256 62 246ZM96 256 150 256 126 247Z"/>
    <path fill="url(#pk-puff)" d="M0 0H200V290H0Z"/>
    <rect x="18" y="47" width="164" height="196" rx="11" fill="url(#pk-panel)" stroke="url(#pk-gold)" stroke-width="3.5" filter="url(#pk-drop)"/>
    <rect x="22.5" y="51.5" width="155" height="187" rx="7.5" fill="none" stroke="#fff" stroke-opacity=".14"/>
    <ellipse cx="100" cy="158" rx="76" ry="72" fill="url(#pk-glow)"/>
    <text x="100" y="80" text-anchor="middle" font-family="Libre Caslon Text, serif" font-weight="700" font-size="23" fill="url(#pk-text)" filter="url(#pk-drop)">GachaMath</text>
    <g filter="url(#pk-drop)"><use href="#euclides" x="41" y="86" width="118" height="127"/></g>
    <text x="100" y="232" text-anchor="middle" font-family="Jost, sans-serif" font-weight="600" font-size="12" fill="#ffe3a0">5 cartas</text>
    <path fill="url(#pk-gold)" d="M0 0H200V32H0ZM0 258H200V290H0Z"/>
    <path fill="url(#pk-ribs)" d="M0 0H200V32H0ZM0 258H200V290H0Z"/>
    <path fill="#fff" fill-opacity=".55" d="M0 30.5H200V32H0ZM0 258H200V259.5H0Z"/>
    <path class="sheen" fill="url(#pk-sheen)" d="M-30 0H30L-40 290H-100Z"/>
  </g></svg>`;

// Minutos entre sobres, con los del fin de semana: «5 minutos (4 los sábados y domingos)».
const clock = () => `${cat.rules.every / 60} minutos (${cat.rules.everyWeekend / 60} los sábados y domingos)`;

// Racha diaria: un fueguito con los días seguidos y una ventana con siete huecos, uno por día.
const FLAME = `<svg viewBox="0 0 32 40" aria-hidden="true"><defs>
  <linearGradient id="fl-a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb347"/><stop offset="1" stop-color="#e2401c"/></linearGradient>
  <linearGradient id="fl-b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset="1" stop-color="#ff8a1a"/></linearGradient>
  <linearGradient id="fl-c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7cf"/><stop offset="1" stop-color="#ffd34d"/></linearGradient></defs>
  <path class="outer" fill="url(#fl-a)" d="M16 1C17 9 27 14 27 26c0 7.5-5 13-11 13S5 33.5 5 26c0-6 3-9.5 5.5-12.5C11 17 12.5 19 14 20 13 13 14 6 16 1Z"/>
  <path fill="url(#fl-b)" d="M16 13c1 5 7 8.5 7 15 0 5-3.2 8.5-7 8.5S9 33 9 28c0-3.5 2-5.5 3.5-7.5.3 2.2 1.3 3.6 2.6 4.3C15 21 15 17 16 13Z"/>
  <path fill="url(#fl-c)" d="M16 24c.8 3 4 4.6 4 8 0 2.6-1.8 4.5-4 4.5s-4-1.9-4-4.5c0-2.5 2-3.6 2.8-5.6.3 1.2.8 2 1.6 2.3.2-1.5 0-3.1-.4-4.7Z"/></svg>`;
let streakSeen = false; // la ventana sale sola una vez por visita

const flameHtml = () => {
  const s = me.streak;
  if (!s) return "";
  return `<button class="flame ${s.day ? "" : "off"} ${s.claimed ? "" : "ready"}" id="flame" type="button"
    aria-label="Racha de ${plural(s.day, "día", "días")}${s.claimed ? "" : ". Tienes sobres por recoger"}">${FLAME}<b class="num">${s.day}</b></button>`;
};

function openStreak() {
  const s = me.streak, box = $("#streak"), max = cat.rules.streakMax;
  const today = s.claimed ? 0 : Math.min(s.day + 1, max), done = Math.min(s.day, max);
  const slots = Array.from({ length: max }, (_, k) => {
    const n = k + 1, state = n === today ? "today" : n <= done ? "done" : "";
    return `<li class="${state}"><span>Día ${n}${n === max ? "+" : ""}</span><b class="num">${n}</b><small>${n === 1 ? "sobre" : "sobres"}</small></li>`;
  }).join("");
  box.innerHTML = `${closeBar}<div class="streakview">
    <div class="flame big ${s.day || !s.claimed ? "" : "off"}">${FLAME}</div>
    <h2>${s.day ? `Racha de ${plural(s.day, "día", "días")}` : "Empieza tu racha"}</h2>
    <ol class="days">${slots}</ol>
    ${s.claimed ? `<p>Ya has recogido los sobres de hoy. Mañana te esperan ${plural(s.reward, "sobre", "sobres")}.</p><button class="btn" data-close>Cerrar</button>`
      : `<button class="btn main" id="daily">Recoger ${plural(s.reward, "sobre", "sobres")}</button>`}
    <p class="mute">Entra cada día: el primero recoges 1 sobre, el segundo 2, y así hasta ${max}. Si te saltas un día, la racha vuelve a empezar.</p></div>`;
  openModal(box);
  $("#daily")?.addEventListener("click", (e) => busy(e.currentTarget, async () => {
    const { reward } = await api("daily");
    toast(reward === 1 ? "Has recogido 1 sobre." : `Has recogido ${reward} sobres.`);
    await refreshMe();
    if (box.open) openStreak();
    if (where().pathname === "/") route();
  }));
}

function home() {
  if (!me) return welcome();
  const total = cat.cards.length;
  const rarest = [...owned.values()].sort((a, b) => byId.get(a.id).n - byId.get(b.id).n).slice(0, 20);
  const recent = me.owned.slice(0, 20);
  const bars = [...cat.rarities].reverse().map((r) => {
    const n = [...owned.keys()].filter((id) => byId.get(id).rarity === r.id).length;
    return n ? `<i style="--c:var(--${r.id});width:${(100 * n) / total}%" title="${r.name}: ${n}"></i>` : "";
  }).join("");
  show(`
    <section class="hero" aria-label="Sobres">${flameHtml()}
      <div class="side"><div class="big num"><span id="packs"></span><small>/ ${me.pack.max}</small></div>
        <p class="mute">Recibes un sobre cada ${clock()}, aunque no estés conectado. Puedes acumular hasta ${me.pack.max}.</p>
        ${me.pity ? `<p class="pity">${me.pity === 1 ? "Tu próximo sobre trae seguro una Mítica o Legendaria." : `Mítica o Legendaria asegurada en ${me.pity} sobres como mucho.`}</p>` : ""}</div>
      <div class="mid"><button class="pack" id="pack" aria-label="Abrir sobre"><span class="spares">${packSvg("spare")}${packSvg("spare")}</span><span class="foil">${packSvg("body")}${packSvg("lid")}</span></button>
        <div class="actions"><button class="btn main" id="open">Abrir sobre</button><button class="btn" id="open-many" hidden></button></div></div>
      <div class="clock"><div class="ring"><svg viewBox="0 0 190 190" aria-hidden="true"><circle cx="95" cy="95" r="84"/><circle class="arc" cx="95" cy="95" r="84" stroke-dasharray="${RING}"/></svg>
        <span class="mute" id="clock-label"></span><b class="num" id="clock"></b></div></div>
    </section>
    ${me.ultra ? `<section class="banner ultra"><span>Tienes todas las cartas. Ahora la Ultralegendaria «Matemáticas» puede salirte en la última carta de un sobre: 1 de cada ${fmt(Math.round(1 / cat.rules.ultra))} sobres.</span></section>` : ""}
    ${me.claimable ? `<section class="banner"><span>Tienes ${plural(me.claimable, "misión completada", "misiones completadas")} con sobres por recoger.</span><a class="btn small" href="#/misiones">Ver misiones</a></section>` : ""}
    <section><div class="head"><h2>Tu colección</h2><a href="#/coleccion">Ver colección completa</a></div>
      <div class="progress" role="img" aria-label="Completado ${pct(me.unique, total)}">${bars}</div>
      <dl class="tally num">
        <div><dt>${fmt(me.unique)} de ${total} cartas</dt><dd>${pct(me.unique, total)}</dd></div>
        <div><dt>${fmt(me.holos)} de ${total} holo</dt><dd>${pct(me.holos, total)}</dd></div>
        <div><dt>cartas en total</dt><dd>${fmt(me.total)}</dd></div>
        <div><dt>sobres abiertos</dt><dd>${fmt(me.opened)}</dd></div>
        <div><dt>puntos, puesto ${fmt(me.rank)}</dt><dd>${fmt(me.score)}</dd></div></dl></section>
    ${recent.length ? `
    <section><h2>Últimas conseguidas</h2><div class="row">${recent.map(ownedCard).join("")}</div></section>
    <section><h2>Tus cartas más raras</h2><div class="row">${rarest.map(ownedCard).join("")}</div></section>` : ""}
    <footer>Retratos de Wikimedia Commons. Cada carta indica su autor y licencia.</footer>`);
  $("#open").onclick = $("#pack").onclick = () => tearPack();
  $("#open-many").onclick = () => tearPack(batch());
  $("#flame")?.addEventListener("click", openStreak);
  if (me.streak && !me.streak.claimed && !streakSeen && !unread()) {
    streakSeen = true;
    openStreak();
  }
  tick();
}

function tick() {
  if (!me) return;
  while (me.nextAt && Date.now() >= me.nextAt) {
    me.pack.packs++;
    me.nextAt = me.pack.packs >= me.pack.max ? null : me.nextAt + me.pack.every * 1000;
  }
  const nav = $("#nav-packs");
  if (nav && nav.textContent !== String(me.pack.packs)) nav.textContent = me.pack.packs;
  if (!$("#clock")) return;
  $("#packs").textContent = me.pack.packs;
  $("#pack").dataset.left = Math.min(3, me.pack.packs); // se ven detrás los que quedan
  $("#open").disabled = $("#open-many").disabled = $("#pack").disabled = opening || me.pack.packs < 1;
  $("#open-many").hidden = batch() < 2;
  $("#open-many").textContent = `Abrir ${batch()} sobres`;
  const left = me.nextAt ? Math.ceil((me.nextAt - Date.now()) / 1000) : 0;
  $("#clock-label").textContent = me.nextAt ? "Próximo sobre" : "Al máximo";
  $("#clock").textContent = me.nextAt ? `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : `${me.pack.packs}`;
  $(".arc").setAttribute("stroke-dashoffset", me.nextAt ? (RING * left) / me.pack.every : 0);
}
setInterval(tick, 500);

// ------------------------------------------------------------------ abrir sobres

let opening = false;

// Cuántos sobres abre el botón múltiple: los que haya, hasta 10.
const batch = () => Math.min(me.pack.packs, 10);
// Cada sobre es una petición y el servidor las atiende de una en una. Si alguna falla, se enseñan los que sí se han abierto.
async function openPacks(n) {
  const all = await Promise.allSettled(Array.from({ length: n }, () => api("open", {})));
  // Una carta que el catálogo no conoce (por ejemplo, si va una versión por detrás) no se enseña.
  const outs = all.filter((r) => r.status === "fulfilled").map((r) => ({ ...r.value, cards: r.value.cards.filter((c) => byId.has(c.id)) }));
  if (!outs.length) throw all[0].reason;
  const rank = (c) => cat.rarities.findIndex((r) => r.id === byId.get(c.id).rarity);
  return {
    count: outs.length,
    ...(({ pack, pity }) => ({ pack, pity }))(outs.reduce((a, b) => (b.pack.packs < a.pack.packs ? b : a))),
    cards: n === 1 ? outs[0].cards : outs.flatMap((o) => o.cards).sort((a, b) => rank(a) - rank(b) || a.holo - b.holo),
  };
}
async function tearPack(n = 1) {
  if (opening || me.pack.packs < 1) return;
  opening = true;
  const pack = $("#pack");
  tick();
  pack.classList.add("tear");
  try {
    const [out] = await Promise.all([openPacks(n), new Promise((ok) => setTimeout(ok, 520))]);
    reveal(out);
  } catch (e) {
    toast(e.message);
    if (!me) route();
    else refreshMe().catch(() => {});
  }
  opening = false;
  $("#pack")?.classList.remove("tear");
  tick();
}
// Etiqueta bajo la carta: si es nueva y si la ha traído el sistema de pena.
const label = (c) => [c.new && "Nueva", c.pity && "Asegurada"].filter(Boolean).join(" · ");

function reveal(out) {
  setPack(out.pack);
  if (out.pity) me.pity = out.pity;
  for (const c of out.cards) {
    const { n = 0, h = 0 } = owned.get(c.id) || {};
    owned.set(c.id, { id: c.id, n: n + !c.holo, h: h + c.holo });
  }
  const box = $("#reveal"), many = out.count > 1;
  // Un sobre suelto se abre como uno de verdad: las cartas en un montón, boca arriba, y se van quitando.
  const stack = many ? "" : `<div class="stack" role="group" aria-label="Montón de cartas">${out.cards.map((c, i) => {
    const card = byId.get(c.id);
    return `<button class="pile" style="--i:${i}" data-i="${i}" aria-label="${esc(card.name)}. Pulsa o desliza para ver la siguiente">
      ${cardHtml(card, { holo: c.holo, tag: "span" })}${label(c) ? `<span class="tag">${label(c)}</span>` : ""}</button>`;
  }).join("")}</div><p class="mute num" id="left"></p>`;
  box.innerHTML = `${closeBar}${stack}<div class="spread${many ? " many" : ""}" ${many ? "" : "hidden"}>${out.cards.map((c, i) => {
    const card = byId.get(c.id);
    return `<button class="flip r-${card.rarity}" style="--i:${i}" data-i="${i}" aria-label="Carta ${i + 1}, boca abajo">
      <span class="turn"><span class="back">${euclid}</span><span class="front">${cardHtml(card, { holo: c.holo, tag: "span" })}</span></span>
      <span class="tag">${label(c)}</span></button>`;
  }).join("")}</div>
  <div class="actions"><p id="sum" hidden></p><button class="btn ${many ? "main" : ""}" id="flip-all">${many ? "Revelar todas" : "Ver todas"}</button>
    <button class="btn main" id="again" hidden>Abrir otro sobre</button><button class="btn" id="again-many" hidden></button><button class="btn" data-close hidden>Cerrar</button></div>`;
  openModal(box);
  box.scrollTop = 0;
  // Las fórmulas se miden al pintarlas: las de la tirada final esperan a que se vea.
  $$(many ? "[data-tex]" : ".stack [data-tex]", box).forEach(paint);

  let again = 0;
  const flips = $$(".flip", box);
  const done = () => {
    if (!flips.every((f) => f.classList.contains("on"))) return;
    $("#flip-all").hidden = true;
    $(".actions [data-close]", box).hidden = false;
    $("#again").hidden = me.pack.packs < 1;
    again = batch();
    $("#again-many").hidden = again < 2;
    $("#again-many").textContent = `Abrir ${again} sobres`;
    const fresh = out.cards.filter((c) => c.new).length, holos = out.cards.filter((c) => c.holo).length;
    $("#sum").hidden = !many;
    $("#sum").textContent = `${out.count} sobres: ${plural(fresh, "carta nueva", "cartas nuevas")}${holos ? ` y ${holos} holo` : ""}`;
    (me.pack.packs < 1 ? $(".actions [data-close]", box) : $("#again")).focus({ preventScroll: true });
  };
  const turn = (f) => {
    const card = byId.get(out.cards[f.dataset.i].id);
    f.classList.add("on");
    f.setAttribute("aria-label", `${card.name}, ${cat.rarities.find((r) => r.id === card.rarity).name}${out.cards[f.dataset.i].holo ? ", holo" : ""}`);
  };
  flips.forEach((f) => (f.onclick = () => {
    if (f.classList.contains("on")) return openDetail(out.cards[f.dataset.i].id, out.cards[f.dataset.i].holo);
    turn(f);
    done();
  }));
  // Varios sobres: se giran todas a la vez y la vista se queda donde está.
  $("#flip-all").onclick = () => {
    if (!many) return spreadOut();
    flips.forEach(turn);
    done();
  };
  if (!many) dealStack();

  // Al acabar el montón se ven las cinco juntas, ya giradas.
  function spreadOut() {
    if (!$(".stack", box)) return;
    $(".stack", box).remove();
    $("#left").remove();
    const spread = $(".spread", box);
    spread.classList.add("shown");
    spread.hidden = false;
    $$("[data-tex]", spread).forEach(paint);
    flips.forEach(turn);
    done();
  }

  // Pulsar la carta de arriba la aparta; arrastrarla la lanza hacia ese lado.
  function dealStack() {
    const piles = $$(".pile", box);
    let top = 0;
    const count = () => { $("#left").textContent = `${top + 1} de ${piles.length}`; };
    const raise = () => {
      piles.forEach((p, i) => { p.classList.toggle("top", i === top); p.tabIndex = i === top ? 0 : -1; });
      count();
      piles[top].focus({ preventScroll: true });
    };
    const discard = (p, dir) => {
      p.classList.remove("top");
      p.classList.add("gone");
      p.style.setProperty("--dir", dir);
      p.style.removeProperty("--dx");
      if (++top >= piles.length) return setTimeout(spreadOut, 280);
      raise();
    };
    let drag = null;
    piles.forEach((p) => {
      p.onpointerdown = (e) => {
        if (!p.classList.contains("top")) return;
        drag = { x: e.clientX, dx: 0, moved: false };
        p.setPointerCapture(e.pointerId);
        p.classList.add("held");
      };
      p.onpointermove = (e) => {
        if (!drag || !p.classList.contains("top")) return;
        drag.dx = e.clientX - drag.x;
        if (Math.abs(drag.dx) > 6) drag.moved = true;
        p.style.setProperty("--dx", `${drag.dx}px`);
      };
      p.onpointercancel = () => {
        drag = null;
        p.classList.remove("held");
        p.style.removeProperty("--dx");
      };
      p.onpointerup = () => {
        if (!drag) return;
        p.classList.remove("held");
        const { dx, moved } = drag;
        drag = moved ? { moved } : null; // un arrastre no cuenta además como pulsación
        if (Math.abs(dx) > 60) discard(p, Math.sign(dx));
        else p.style.removeProperty("--dx");
      };
      p.onclick = () => {
        const moved = drag?.moved;
        drag = null;
        if (!moved && p.classList.contains("top")) discard(p, -1);
      };
    });
    raise();
  }
  $("#again").onclick = (e) => busy(e.target, async () => reveal(await openPacks(1)));
  $("#again-many").onclick = (e) => busy(e.target, async () => reveal(await openPacks(again)));
}

$("#reveal").addEventListener("close", async () => {
  await refreshMe().catch((e) => toast(e.message));
  route();
});

// ------------------------------------------------------------------ cuentas

function accountForm(mode) {
  const isNew = mode === "register";
  return `<form class="form" data-auth="${mode}">
    <h2>${isNew ? "Crea tu cuenta" : "Entra en tu cuenta"}</h2>
    <label>Usuario<input name="name" required minlength="3" maxlength="${cat.rules.nameMax}" pattern="[A-Za-z0-9_]+" title="Letras sin tilde, números y guiones bajos" autocomplete="username" autocapitalize="none" spellcheck="false"></label>
    <label>Contraseña<input name="password" type="password" required ${isNew ? 'minlength="8" maxlength="72"' : 'maxlength="128"'} autocomplete="${isNew ? "new-password" : "current-password"}"></label>
    ${isNew ? '<p class="mute">Mínimo 8 caracteres. Apúntala: sin correo no hay forma de recuperarla.</p>' : ""}
    <p class="error" role="alert"></p>
    <button class="btn main">${isNew ? "Crear cuenta" : "Entrar"}</button>
    <p>${isNew ? "¿Ya tienes cuenta?" : "¿Aún no tienes cuenta?"} <button type="button" class="link" data-swap="${isNew ? "login" : "register"}">${isNew ? "Entra" : "Créala"}</button></p></form>`;
}

function wireAuth() {
  const form = $("[data-auth]");
  $("[data-swap]").onclick = (e) => {
    form.outerHTML = accountForm(e.target.dataset.swap);
    wireAuth();
    $("[data-auth] input").focus();
  };
  form.onsubmit = async (e) => {
    e.preventDefault();
    const button = $(".btn", form);
    button.disabled = true;
    try {
      setMe(await api(form.dataset.auth, Object.fromEntries(new FormData(form))));
      go("/");
    } catch (err) {
      $(".error", form).textContent = err.message;
      button.disabled = false;
    }
  };
}

function welcome() {
  const fan = ["leonhard-euler", "hipotesis-de-riemann", "conjunto-de-mandelbrot"].map((id) => byId.get(id));
  show(`<section class="welcome">
    <div><h1>Colecciona las matemáticas, carta a carta</h1>
      <p class="lead">${cat.cards.length} cartas de matemáticos, teoremas, definiciones y conjeturas. Las Legendarias son los siete problemas del milenio y cuatro máquinas que demuestran: Claude, ChatGPT, Gemini y Lean. Recibes un sobre cada ${clock()} y empiezas con 10.</p>
      ${accountForm("register")}</div>
    <div class="fan">${fan.map((c, i) => cardHtml(c, { holo: i === 1 })).join("")}</div></section>`);
  wireAuth();
}

function loginPage() {
  if (me) return go("/");
  show(`<section>${accountForm("login")}</section>`, "Entrar");
  wireAuth();
}

function account() {
  show(`<section><h1>${esc(me.name)}</h1><p class="lead">Juegas desde el ${new Date(me.created * 1000).toLocaleDateString("es-ES", { dateStyle: "long" })}. <a href="#/jugador/${esc(me.name)}">Ver tu perfil público</a></p>
    <button class="btn" id="logout">Cerrar sesión</button></section>
    <section><form class="form" id="pw"><h2>Cambia tu contraseña</h2>
      <input type="text" name="user" value="${esc(me.name)}" autocomplete="username" hidden>
      <label>Contraseña actual<input type="password" name="old" required autocomplete="current-password"></label>
      <label>Contraseña nueva<input type="password" name="new" required minlength="8" maxlength="72" autocomplete="new-password"></label>
      <button class="btn main">Cambiar contraseña</button></form></section>`, "Cuenta");
  $("#logout").onclick = (e) => busy(e.target, async () => { await api("logout", {}); setMe(null); go("/"); });
  $("#pw").onsubmit = (e) => {
    e.preventDefault();
    busy($("#pw .btn"), async () => {
      await api("password", { name: me.name, old: e.target.old.value, new: e.target.new.value });
      e.target.reset();
      toast("Contraseña cambiada. Se han cerrado tus otras sesiones.");
    });
  };
}

// ------------------------------------------------------------------ rejillas con filtros

const options = (entries, all) => `<option value="">${all}</option>` + entries.map(([v, t]) => `<option value="${v}">${esc(t)}</option>`).join("");

function filterBar(status) {
  return `<form class="filters" role="search">
    <input type="search" name="q" placeholder="Buscar carta" aria-label="Buscar carta">
    ${status ? `<select name="status" aria-label="Estado">${status.map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select>` : ""}
    <select name="rarity" aria-label="Rareza">${options([...cat.rarities].reverse().map((r) => [r.id, r.name]), "Todas las rarezas")}</select>
    <select name="type" aria-label="Categoría">${options(Object.entries(cat.types), "Todas las categorías")}</select>
    <select name="field" aria-label="Campo">${options(Object.entries(cat.fields), "Todos los campos")}</select>
    <select name="group" aria-label="Grupo de la ANEM" hidden>${options(Object.entries(cat.groups), "Toda la ANEM")}</select></form>
    <p class="mute num" id="found" role="status"></p><br><div class="grid"></div>`;
}

const STATUS = {
  all: () => true, have: (o) => o, miss: (o) => !o, dup: (o) => o && o.n + o.h > 1, holo: (o) => o?.h,
  up: (o) => o?.n > cat.rules.upgrade,
};

// have: Map de cartas del jugador cuya colección se muestra, o null en el catálogo.
function wireGrid(have) {
  const form = $(".filters"), grid = $(".grid");
  const draw = () => {
    const f = Object.fromEntries(new FormData(form)), q = fold(f.q.trim());
    // Los grupos (Junta, comités, equipos...) solo existen dentro de la categoría ANEM.
    form.group.hidden = f.type !== "anem";
    const group = f.type === "anem" && f.group;
    const list = cat.cards.filter((c) => (!f.rarity || c.rarity === f.rarity) && (!f.type || c.type === f.type) && (!f.field || c.field === f.field)
      && (!group || c.groups?.includes(group))
      && (!q || fold(`${c.name} ${c.meta}`).includes(q)) && (!have || STATUS[f.status](have.get(c.id))));
    $("#found").textContent = plural(list.length, "carta", "cartas");
    grid.innerHTML = list.length ? list.map((c) => {
      const o = have?.get(c.id);
      return cardHtml(c, { holo: o?.h > 0, count: o ? o.n + o.h : 0, missing: !!have && !o });
    }).join("") : "";
    if (!list.length) $("#found").textContent = "Ninguna carta cumple estos filtros. Quita alguno para ver más.";
    activate(grid);
  };
  form.onsubmit = (e) => e.preventDefault();
  form.oninput = draw;
  draw();
}

// Los enlaces de las minicolecciones llegan con filtros: #/coleccion?type=libros&status=miss
function collectionPage(_, query) {
  // Cuántas holo saldrían mejorando todo lo posible: de cada carta, una por cada grupo de repetidas.
  const cost = cat.rules.upgrade, ups = [...owned.values()].map((o) => (o.n > cost ? Math.floor((o.n - 1) / cost) : 0)).filter(Boolean);
  const holos = ups.reduce((a, b) => a + b, 0);
  show(`<section><div class="head"><h1>Tu colección</h1><span class="num mute">${fmt(me.unique)} de ${cat.cards.length}, ${pct(me.unique, cat.cards.length)}</span></div>
    <p class="lead">Con ${cost + 1} copias normales de una carta puedes mejorar una a holo: ábrela y pulsa «Mejorar a holo».</p>
    ${holos ? `<p class="upgrade-all"><button class="btn main" id="upgrade-all">Mejorar a holo todas las posibles</button>
      <span class="mute">${plural(holos, "holo nueva", "holos nuevas")} en ${plural(ups.length, "carta", "cartas")}, a cambio de ${fmt(holos * cost)} copias repetidas.</span></p>` : ""}
    ${filterBar([["all", "Todas"], ["have", "Las que tengo"], ["miss", "Las que me faltan"], ["dup", "Repetidas"], ["holo", "Holo"], ["up", "Se pueden mejorar a holo"]])}</section>`, "Colección");
  const form = $(".filters");
  for (const k of ["type", "field", "group", "status", "rarity"]) if (query?.get(k) && form[k]) form[k].value = query.get(k);
  wireGrid(owned);
  $("#upgrade-all")?.addEventListener("click", (e) => busy(e.currentTarget, async () => {
    if (!confirm(`Se cambiarán ${fmt(holos * cost)} copias repetidas por ${plural(holos, "holo", "holos")}. De cada carta te quedas al menos con una normal. ¿Seguimos?`)) return;
    const r = await api("upgrade/all");
    await refreshMe();
    toast(`Tienes ${plural(r.holos, "holo nueva", "holos nuevas")} en ${plural(r.cards, "carta", "cartas")}.`);
    route();
  }));
}

function cardsPage() {
  const rows = [...cat.rarities].reverse().map((r) => {
    const n = cat.cards.filter((c) => c.rarity === r.id).length;
    return `<tr class="r-${r.id}"><th scope="row"><span class="sw"></span>${r.name}</th><td>${n}</td><td>${r.odds ? pct(r.odds, 1) : "Al completar"}</td><td>${fmt(r.points)}</td></tr>`;
  }).join("");
  show(`<section><h1>Todas las cartas</h1>
    <p class="lead">Cada sobre trae ${cat.rules.size} cartas. Cuatro siguen estas probabilidades y la quinta es siempre Rara o mejor. Cualquiera puede salir en versión holo, y ocurre 1 de cada ${fmt(Math.round(1 / cat.rules.holo))} veces.
      Si pasan ${cat.rules.pity} sobres seguidos sin Mítica ni Legendaria, el siguiente trae una seguro: Legendaria el ${pct(cat.rules.pityLegendary, 1)} de las veces y Mítica el resto.</p>
    <p class="lead">La Ultralegendaria, «Matemáticas», solo puede salirle a quien ya tiene todas las demás cartas: en la última carta de 1 de cada ${fmt(Math.round(1 / cat.rules.ultra))} sobres. No se puede intercambiar.</p>
    <table class="odds num"><thead><tr><th scope="col">Rareza</th><th scope="col">Cartas</th><th scope="col">Probabilidad</th><th scope="col">Puntos</th></tr></thead><tbody>${rows}</tbody></table>
    ${filterBar()}</section>`, "Cartas");
  wireGrid(null);
}

async function playerPage(name) {
  const p = await api("player", { name });
  const total = cat.cards.length, self = me?.name === p.name;
  return () => {
    show(`<section><div class="head"><h1>${esc(p.name)}</h1>${me && !self ? `<a class="btn main" href="#/intercambios/${esc(p.name)}">Proponer intercambio</a>` : ""}</div>
      <dl class="tally num"><div><dt>puesto</dt><dd>${fmt(p.rank)}</dd></div><div><dt>puntos</dt><dd>${fmt(p.score)}</dd></div>
        <div><dt>${p.unique} de ${total} cartas</dt><dd>${pct(p.unique, total)}</dd></div><div><dt>${p.holos} de ${total} holo</dt><dd>${pct(p.holos, total)}</dd></div>
        <div><dt>sobres abiertos</dt><dd>${fmt(p.opened)}</dd></div></dl></section>
      <section>${filterBar([["have", "Las que tiene"], ["dup", "Repetidas"], ["holo", "Holo"], ["miss", "Las que le faltan"]])}</section>`, p.name);
    const theirs = new Map(p.owned.map((o) => [o.id, o]));
    viewing = { name: p.name, owned: theirs };
    wireGrid(theirs);
  };
}

// ------------------------------------------------------------------ clasificación

async function leaderboardPage(_, query) {
  const page = query.get("p") || 1, q = query.get("q") || "";
  const [b] = await Promise.all([api("leaderboard", { page, q }), me && refreshMe()]);
  const total = cat.cards.length;
  const url = (p) => `/clasificacion?p=${p}${q ? "&q=" + encodeURIComponent(q) : ""}`;
  const step = (p, text, on) => (on ? `<a class="btn small" href="#${url(p)}">${text}</a>` : `<span class="btn small" style="opacity:.4" aria-hidden="true">${text}</span>`);
  return () => {
    show(`<section><h1>Clasificación</h1>
      <p class="lead">La primera copia de una carta vale más cuanto más rara es: ${cat.rarities.map((r) => `${r.name} ${fmt(r.points)}`).join(", ")}. Cada copia extra suma menos: la mitad la segunda, un tercio la tercera, y así. Las holo cuentan primero y valen ${cat.rules.holoMult} veces más.</p>
      <form class="filters"><input type="search" name="q" value="${esc(q)}" placeholder="Buscar jugador" aria-label="Buscar jugador" maxlength="${cat.rules.nameMax}"><button class="btn">Buscar</button></form>
      ${me ? `<p>Estás en el puesto <a href="#/clasificacion?p=${Math.ceil(me.rank / 50)}">${fmt(me.rank)}</a> de ${plural(b.players, "jugador", "jugadores")}.</p>` : ""}
      ${b.pages > 1 ? `<nav class="pager" aria-label="Páginas">${step(1, "Primera", b.page > 1)}${step(b.page - 1, "Anterior", b.page > 1)}<span class="num">Página ${fmt(b.page)} de ${fmt(b.pages)}</span>${step(b.page + 1, "Siguiente", b.page < b.pages)}${step(b.pages, "Última", b.page < b.pages)}</nav>` : "<br>"}
      ${b.rows.length ? `<ol class="board num">${b.rows.map((r) => `<li class="p${r.rank} ${me?.name === r.name ? "you" : ""}">
        <span class="pos">${fmt(r.rank)}</span><a class="name" href="#/jugador/${esc(r.name)}">${esc(r.name)}</a>
        <span>${pct(r.holos, total)} holo</span><span>${fmt(r.score)} pts</span><span>${plural(r.unique, "carta", "cartas")}</span></li>`).join("")}</ol>`
      : `<p class="empty">${q ? "No hay ningún jugador con ese nombre." : "Aún no hay jugadores. Crea una cuenta y serás el primer puesto."}</p>`}</section>`, "Clasificación");
    $(".filters").onsubmit = (e) => { e.preventDefault(); go("/clasificacion?q=" + encodeURIComponent(e.target.q.value.trim())); };
  };
}

// ------------------------------------------------------------------ misiones

async function questsPage() {
  const data = await api("quests");
  const h = Math.floor(data.reset / 3600), m = Math.floor((data.reset % 3600) / 60);
  // Las minicolecciones llevan a la colección filtrada en las cartas que faltan.
  const filter = (q) => {
    if (q.id.startsWith("c-g-")) return `#/coleccion?type=anem&group=${q.id.slice(4)}&status=miss`;
    const k = q.id.slice(2); return `#/coleccion?${k in cat.fields ? "field" : "type"}=${k}&status=miss`;
  };
  const item = (q) => `<div class="quest ${q.claimed ? "claimed" : ""}"><span>${q.text}${q.id.startsWith("c-") && !q.done ? ` <a class="small" href="${filter(q)}">Ver las que faltan</a>` : ""}</span>
    <div class="progress" role="img" aria-label="${q.n} de ${q.goal}"><i style="width:${(100 * q.n) / q.goal}%"></i></div>
    <span class="num">${fmt(q.n)} de ${fmt(q.goal)}</span>
    ${q.claimed ? '<span class="btn small none">Recogida</span>' : `<button class="btn small ${q.done ? "main" : ""}" data-claim="${q.id}" ${q.done ? "" : "disabled"}>${plural(q.reward, "sobre", "sobres")}</button>`}</div>`;
  return () => {
    show(`<section><h1>Misiones</h1><p class="lead">Los sobres de las misiones pueden superar el máximo de ${cat.rules.max}. Mientras lo superes, el contador de sobres se detiene.</p>
      <div class="head"><h2>Diarias</h2><span class="mute">Se renuevan en ${h} h ${m} min</span></div><div class="quests">${data.quests.filter((q) => q.daily).map(item).join("")}</div></section>
      <section><div class="head"><h2>Logros</h2></div><div class="quests">${data.quests.filter((q) => !q.daily && !q.id.startsWith("c-")).map(item).join("")}</div></section>
      <section><div class="head"><h2>Minicolecciones</h2></div><p class="lead">Consigue a la vez todas las cartas de un campo o de una categoría. Cuentan todas las que tienes, también las de los intercambios, y cada premio se recoge una vez.</p>
        <div class="quests">${data.quests.filter((q) => q.id.startsWith("c-")).map(item).join("")}</div></section>`, "Misiones");
    $$("[data-claim]").forEach((b) => (b.onclick = () => busy(b, async () => {
      const { reward } = await api("claim", { id: b.dataset.claim });
      toast(reward === 1 ? "Has recogido 1 sobre." : `Has recogido ${reward} sobres.`);
      await refreshMe();
      route();
    })));
  };
}

// ------------------------------------------------------------------ notas

const SEEN = "gachamath.notas";
function unread() {
  try { return localStorage.getItem(SEEN) !== NOTES[0].id; } catch { return false; }
}

// Ventana de novedades: sale sola una vez a quien aún no ha leído la última nota.
const noteHtml = (n) => `<article class="note"><p class="mute">${n.date}</p><h2>${n.title}</h2>
  ${n.sections.map(([head, items]) => `<h3>${head}</h3><ul>${items.map((i) => `<li>${i}</li>`).join("")}</ul>`).join("")}</article>`;
let newsShown = false;
function openNews() {
  newsShown = true;
  const box = $("#news");
  box.innerHTML = `${closeBar}<div class="newsview"><p class="kicker">Novedades</p>${noteHtml(NOTES[0])}
    <div class="actions"><button class="btn main" data-close>Entendido</button><button class="btn" id="all-notes">Ver todas las notas</button></div></div>`;
  openModal(box);
  box.scrollTop = 0;
  try { localStorage.setItem(SEEN, NOTES[0].id); } catch {}
  drawHeader();
}
$("#news").addEventListener("close", () => {
  // Después de las novedades, la racha si toca.
  if (where().pathname === "/" && me?.streak && !me.streak.claimed && !streakSeen) {
    streakSeen = true;
    openStreak();
  }
});
$("#news").addEventListener("click", (e) => {
  if (!e.target.closest("#all-notes")) return;
  $("#news").close();
  setTimeout(() => go("/notas"), 150); // después de que el cierre deshaga su paso en el historial
});

function notesPage() {
  show(`<section class="notes"><h1>Notas</h1><p class="lead">Lo que ha cambiado en GachaMath, de lo más nuevo a lo más antiguo.</p>
    ${NOTES.map(noteHtml).join("")}</section>`, "Notas");
  try { localStorage.setItem(SEEN, NOTES[0].id); } catch {}
  drawHeader();
}

// ------------------------------------------------------------------ mercado

const ago = (t) => {
  const s = Math.max(0, Date.now() / 1000 - t);
  return s < 3600 ? `hace ${plural(Math.max(1, Math.floor(s / 60)), "minuto", "minutos")}`
    : s < 86400 ? `hace ${plural(Math.floor(s / 3600), "hora", "horas")}` : `hace ${plural(Math.floor(s / 86400), "día", "días")}`;
};
// Copia que puedes dar para una petición: la misma versión; para una normal también vale una holo.
const canGive = (r) => {
  const o = owned.get(r.card);
  return o ? (r.holo ? o.h > 0 : o.n > 0 || o.h > 0) : false;
};

async function marketPage(_, query) {
  const [m] = await Promise.all([api("market"), refreshMe()]);
  const max = cat.rules.marketMax, full = m.mine.length >= max;
  const tradable = (c) => c.rarity !== "ultralegendary";
  return () => {
    const ask = (r) => `<article class="ask">${chip({ id: r.card, holo: r.holo })}
      <p><a href="#/jugador/${encodeURIComponent(r.name)}">${esc(r.name)}</a> la pide<br><span class="mute">${ago(r.created)}</span></p>
      ${canGive(r) ? `<a class="btn main small" href="#/intercambios/${encodeURIComponent(r.name)}?da=${encodeURIComponent(r.card)}${r.holo ? "&holo" : ""}">Ofrecérsela</a>`
        : '<span class="mute">No la tienes</span>'}</article>`;
    show(`<section><h1>Mercado</h1><p class="lead">Pide las cartas que te faltan. Los demás jugadores ven tus peticiones y pueden ofrecértelas a cambio de alguna carta tuya. La petición se cierra sola cuando consigues la carta.</p></section>
      <section><div class="head"><h2>Tus peticiones</h2><span class="mute num">${m.mine.length} de ${max}</span></div>
        <div class="asks">${m.mine.map((r) => `<article class="ask">${chip({ id: r.card, holo: r.holo })}<p class="mute">${ago(r.created)}</p>
          <button class="btn small" data-drop="${r.id}">Retirar</button></article>`).join("") || '<p class="mute">Aún no has pedido ninguna carta.</p>'}</div>
        ${full ? `<p class="mute">Tienes ${max} peticiones abiertas. Retira alguna para pedir otra.</p>` : `
        <form class="filters wish"><input type="search" name="q" placeholder="Busca la carta que quieres" aria-label="Busca la carta que quieres" autocomplete="off">
          <label class="check"><input type="checkbox" name="holo">En holo</label></form>
        <div class="pool wishes" aria-live="polite"></div>`}</section>
      <section><div class="head"><h2>Lo que piden los demás</h2><label class="check"><input type="checkbox" id="giveable" ${query.has("todas") ? "" : "checked"}>Solo las que puedo dar</label></div>
        <div class="asks" id="others"></div></section>`, "Mercado");

    const others = () => {
      const only = $("#giveable").checked, list = m.others.filter((r) => !only || canGive(r));
      $("#others").innerHTML = list.map(ask).join("")
        || `<p class="mute">${m.others.length ? "Nadie pide ahora mismo cartas que tú tengas." : "Todavía nadie ha pedido ninguna carta."}</p>`;
    };
    $("#giveable").onchange = others;
    others();

    $$("[data-drop]").forEach((b) => (b.onclick = () => busy(b, async () => {
      await api("unrequest", { id: +b.dataset.drop });
      toast("Petición retirada.");
      route();
    })));

    const form = $(".wish");
    if (!form) return;
    const wishes = $(".wishes");
    const draw = () => {
      const q = fold(form.q.value.trim()), holo = form.holo.checked;
      if (!q) return (wishes.innerHTML = `<p class="mute">Escribe el nombre de una carta que ${holo ? "no tengas en holo" : "te falte"}.</p>`);
      const asked = new Set(m.mine.map((r) => r.card + (r.holo ? "*" : "")));
      const hits = cat.cards.filter((c) => {
        const o = owned.get(c.id);
        return tradable(c) && fold(c.name).includes(q) && !(o && (o.h || (!holo && o.n))) && !asked.has(c.id + (holo ? "*" : ""));
      });
      wishes.innerHTML = hits.slice(0, 30).map((c) => chip({ id: c.id, holo }, `data-wish="${c.id}"`, "Pedir")).join("")
        + (hits.length > 30 ? `<p class="mute">Y ${hits.length - 30} más. Escribe algo más concreto.</p>` : "")
        || '<p class="mute">No hay ninguna carta con ese nombre que puedas pedir.</p>';
    };
    form.oninput = draw;
    form.onsubmit = (e) => e.preventDefault();
    wishes.onclick = (e) => {
      const b = e.target.closest("[data-wish]");
      if (b) busy(b, async () => {
        await api("request", { id: b.dataset.wish, holo: form.holo.checked });
        toast(`Has pedido ${byId.get(b.dataset.wish).name}${form.holo.checked ? " en holo" : ""}.`);
        route();
      });
    };
    draw();
  };
}

// ------------------------------------------------------------------ intercambios

const chip = (item, attrs = "", note = "") => {
  const c = byId.get(item.id);
  attrs ||= `data-card="${item.id}" ${item.holo ? "data-holo" : ""}`;
  return `<button type="button" class="chip r-${c.rarity}" ${attrs}><span>${esc(c.name)}${item.holo ? ' <span class="is-holo">holo</span>' : ""}</span><span class="mute">${note}</span></button>`;
};
const STATES = { accepted: "aceptado", declined: "rechazado", cancelled: "cancelado" };

async function tradesPage() {
  const [list] = await Promise.all([api("trades"), refreshMe()]);
  const pending = list.filter((t) => t.status === "pending"), closed = list.filter((t) => t.status !== "pending");
  const box = (t) => {
    const title = t.status !== "pending" ? `Con ${t.with}, ${STATES[t.status]}` : t.mine ? `Propuesta enviada a ${t.with}` : `${t.with} te propone un intercambio`;
    const note = t.note ? `<blockquote class="note"><span class="mute">${t.mine ? "Tu mensaje" : `Mensaje de ${esc(t.with)}`}</span>${esc(t.note)}</blockquote>` : "";
    return `<article class="trade"><h3>${esc(title)}</h3>${note}<div>Das<div class="chips">${t.give.map((i) => chip(i)).join("")}</div></div>
      <div>Recibes<div class="chips">${t.get.map((i) => chip(i, "", me && !owned.has(i.id) ? "No la tienes" : "")).join("")}</div></div>
      ${t.status === "pending" ? `<div class="actions">${t.mine ? "" : `<button class="btn main small" data-answer="${t.id}" data-yes>Aceptar</button>`}<button class="btn small" data-answer="${t.id}">${t.mine ? "Cancelar" : "Rechazar"}</button></div>` : ""}</article>`;
  };
  return () => {
    show(`<section><h1>Intercambios</h1><p class="lead">Escribe el nombre de otro jugador, o solo las primeras letras, para ver sus cartas y proponerle un cambio. Las cartas solo se mueven si la otra persona acepta.</p>
      <p class="mute">Para intercambiar, los dos necesitáis ${cat.rules.tradeHours} horas de antigüedad y ${cat.rules.tradeOpened} sobres abiertos. Un lado no puede valer más de ${cat.rules.tradeRatio} veces lo que el otro, y hay un máximo de ${cat.rules.tradeDaily} intercambios al día.</p><br>
      <form class="inline" id="who"><div class="combo"><input name="name" placeholder="Nombre del jugador" aria-label="Nombre del jugador" required maxlength="${cat.rules.nameMax}" autocapitalize="none" autocomplete="off" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="who-list"><ul class="suggest" id="who-list" role="listbox" aria-label="Jugadores" hidden></ul></div><button class="btn main">Ver sus cartas</button></form></section>
      <section><h2>Pendientes</h2><br>${pending.map(box).join("") || '<p class="mute">No tienes propuestas pendientes.</p>'}</section>
      ${closed.length ? `<section><h2>Anteriores</h2><br>${closed.map(box).join("")}</section>` : ""}`, "Intercambios");
    const visit = (name) => go("/intercambios/" + encodeURIComponent(name));
    $("#who").onsubmit = (e) => { e.preventDefault(); visit(e.target.name.value.trim()); };
    suggestNames($("#who"), visit);
    $$("[data-answer]").forEach((b) => (b.onclick = () => busy(b, async () => {
      const { status } = await api("trade/answer", { id: +b.dataset.answer, accept: "yes" in b.dataset });
      toast({ accepted: "Intercambio completado.", declined: "Propuesta rechazada.", cancelled: "Propuesta cancelada." }[status]);
      await refreshMe();
      route();
    })));
  };
}

// Sugiere nombres de jugadores mientras escribes: con las flechas o el ratón eliges uno.
function suggestNames(form, pick) {
  const input = form.name, list = $(".suggest", form);
  let timer, asked = 0, active = -1, names = [];
  const close = () => { list.hidden = true; input.setAttribute("aria-expanded", "false"); mark(-1); };
  const mark = (i) => {
    active = i;
    $$("li[data-name]", list).forEach((li, j) => li.setAttribute("aria-selected", j === i));
    if (i < 0) return input.removeAttribute("aria-activedescendant");
    input.setAttribute("aria-activedescendant", "who-" + i);
    list.children[i].scrollIntoView({ block: "nearest" });
  };
  const bold = (name, q) => {
    const at = fold(name).indexOf(fold(q));
    return at < 0 ? esc(name) : esc(name.slice(0, at)) + "<b>" + esc(name.slice(at, at + q.length)) + "</b>" + esc(name.slice(at + q.length));
  };
  const draw = (q) => {
    list.innerHTML = names.length
      ? names.map((n, i) => `<li id="who-${i}" role="option" aria-selected="false" data-name="${esc(n)}">${bold(n, q)}</li>`).join("")
      : '<li class="none" aria-disabled="true">Ningún jugador se llama así</li>';
    list.hidden = false;
    input.setAttribute("aria-expanded", "true");
    mark(-1);
  };
  input.oninput = () => {
    clearTimeout(timer);
    const q = input.value.trim();
    names = [];
    if (!q) return close();
    timer = setTimeout(async () => {
      const mine = ++asked;
      try {
        const found = await api("names", { q });
        if (mine === asked && input.value.trim() === q) (names = found), draw(q);
      } catch { close(); }
    }, 150);
  };
  input.onkeydown = (e) => {
    if (list.hidden || !names.length) return;
    const n = names.length;
    if (e.key === "ArrowDown") e.preventDefault(), mark((active + 1) % n);
    else if (e.key === "ArrowUp") e.preventDefault(), mark(active <= 0 ? n - 1 : active - 1);
    else if (e.key === "Enter" && active >= 0) e.preventDefault(), pick(names[active]);
    else if (e.key === "Escape") e.preventDefault(), close();
  };
  input.onblur = close;
  input.onfocus = () => input.value.trim() && input.oninput();
  list.onpointerdown = (e) => e.preventDefault(); // que el campo no pierda el foco al pulsar
  list.onclick = (e) => { const li = e.target.closest("li[data-name]"); if (li) pick(li.dataset.name); };
}

async function newTradePage(name, query) {
  const other = await api("player", { name });
  if (other.name === me.name) throw new Error("No puedes intercambiar contigo.");
  const theirs = new Map(other.owned.map((o) => [o.id, o]));
  const tradable = (id) => byId.get(id).rarity !== "ultralegendary";
  const sides = {
    get: { title: `Recibes de ${other.name}`, from: theirs, to: owned, label: "Solo las que me faltan", picks: [] },
    give: { title: "Das", from: owned, to: theirs, label: `Solo las que le faltan a ${other.name}`, picks: [] },
  };
  // Desde el mercado: la carta que pide ya va en tu lado.
  const asked = query?.get("da"), mine = asked && owned.get(asked);
  if (mine && tradable(asked)) {
    const holo = query.has("holo") || !mine.n;
    if (holo ? mine.h : mine.n) sides.give.picks.push({ id: asked, holo, max: holo ? mine.h : mine.n });
  }
  return () => {
    viewing = { name: other.name, owned: theirs };
    show(`<section><h1>Intercambio con ${esc(other.name)}</h1><p class="lead">Pulsa una carta para añadirla y vuelve a pulsarla en la lista de arriba para quitarla. Máximo ${cat.rules.tradeMax} por lado.</p>
      ${sides.give.picks.length ? `<p class="banner"><span>${esc(other.name)} ha pedido ${esc(byId.get(asked).name)} en el mercado y ya está en tu lado. Elige qué quieres a cambio.</span></p>` : ""}
      <div class="desk">${Object.entries(sides).map(([k, s]) => `<div data-side="${k}"><h2>${esc(s.title)}</h2><div class="tray"></div>
        <div class="filters"><input type="search" placeholder="Buscar carta" aria-label="Buscar carta"><label class="check"><input type="checkbox" name="miss">${esc(s.label)}</label><label class="check"><input type="checkbox" name="dup">Solo repetidas</label></div>
        <div class="pool"></div></div>`).join("")}</div><br>
      <p class="mute" id="worth"></p>
      <label class="message">Mensaje para ${esc(other.name)} <span class="mute">(opcional)</span>
        <textarea id="note" rows="2" maxlength="${cat.rules.noteMax}" placeholder="Por ejemplo: te cambio esta por la que pediste en el mercado"></textarea></label>
      <button class="btn main" id="send" disabled>Enviar propuesta</button></section>`, "Nuevo intercambio");

    for (const [k, s] of Object.entries(sides)) {
      const root = $(`[data-side=${k}]`), pool = $(".pool", root);
      const items = cat.cards.flatMap((c) => {
        const o = s.from.get(c.id);
        return o && tradable(c.id) ? [...(o.h ? [{ id: c.id, holo: true, max: o.h }] : []), ...(o.n ? [{ id: c.id, holo: false, max: o.n }] : [])] : [];
      });
      const same = (a) => (b) => a.id === b.id && a.holo === b.holo;
      const drawTray = () => {
        $(".tray", root).innerHTML = s.picks.length ? `<div class="chips">${s.picks.map((p, i) => chip(p, `data-drop="${i}"`, "Quitar")).join("")}</div>` : '<p class="mute">Aún no has elegido ninguna carta.</p>';
        const worth = (side) => side.picks.reduce((sum, p) => sum + cat.rarities.find((r) => r.id === byId.get(p.id).rarity).points * (p.holo ? cat.rules.holoMult : 1), 0);
        const get = worth(sides.get), give = worth(sides.give), fair = Math.max(get, give) <= Math.min(get, give) * cat.rules.tradeRatio;
        $("#worth").textContent = get && give ? `Recibes ${fmt(get)} puntos y das ${fmt(give)}.${fair ? "" : ` Un lado no puede valer más de ${cat.rules.tradeRatio} veces lo que el otro.`}` : "";
        $("#send").disabled = !get || !give || !fair;
      };
      const drawPool = () => {
        const q = fold($("input[type=search]", root).value.trim()), miss = $("[name=miss]", root).checked, dup = $("[name=dup]", root).checked;
        pool.innerHTML = items.map((it, i) => {
          const o = s.from.get(it.id);
          if ((q && !fold(byId.get(it.id).name).includes(q)) || (miss && s.to.has(it.id)) || (dup && o.n + o.h < 2)) return "";
          return chip(it, `data-add="${i}"`, it.max > 1 ? `×${it.max}` : "");
        }).join("") || '<p class="mute">No hay cartas que mostrar.</p>';
      };
      root.oninput = drawPool;
      root.onclick = (e) => {
        const b = e.target.closest("[data-add],[data-drop]");
        if (!b) return;
        if (b.dataset.drop) s.picks.splice(+b.dataset.drop, 1);
        else {
          const it = items[b.dataset.add];
          if (s.picks.length >= cat.rules.tradeMax) return toast(`Máximo ${cat.rules.tradeMax} cartas por lado.`);
          if (s.picks.filter(same(it)).length >= it.max) return toast("No hay más copias de esa carta.");
          s.picks.push(it);
        }
        drawTray();
      };
      drawTray();
      drawPool();
    }
    $("#send").onclick = (e) => busy(e.target, async () => {
      const strip = (s) => s.picks.map(({ id, holo }) => ({ id, holo }));
      await api("trade", { to: other.name, give: strip(sides.give), want: strip(sides.get), note: $("#note").value.trim() });
      toast(`Propuesta enviada a ${other.name}.`);
      go("/intercambios");
    });
  };
}

// ------------------------------------------------------------------ chat

// El último mensaje que has visto se guarda en el navegador: si hay otros más nuevos, sale un punto en «Chat».
const CHAT_SEEN = "gachamath.chat";
const chatUnread = () => !!me?.chat && me.chat > +(localStorage.getItem(CHAT_SEEN) || 0) && where().pathname !== "/chat";
let chatTimer;

async function chatPage() {
  let msgs = await api("chat");
  return () => {
    show(`<section class="chat"><h1>Chat</h1><p class="lead">Un chat para todos los jugadores. Se ven los últimos mensajes y se borran a la semana. Sé amable.</p>
      <ol class="msgs" id="msgs" aria-live="polite"></ol>
      <form class="say" id="say"><input name="text" maxlength="${cat.rules.chatMax}" placeholder="Escribe un mensaje" aria-label="Mensaje" autocomplete="off" required>
        <button class="btn main">Enviar</button></form></section>`, "Chat");
    const box = $("#msgs"), form = $("#say"), mine = visit;
    const time = (t) => new Date(t * 1000).toLocaleString("es-ES", { weekday: "short", hour: "2-digit", minute: "2-digit" });
    const line = (m) => `<li class="${m.mine ? "mine" : ""}"><a href="#/jugador/${encodeURIComponent(m.name)}">${esc(m.name)}</a> <span class="mute">${time(m.created)}</span><p>${esc(m.text)}</p></li>`;
    const draw = (add) => {
      const near = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
      if (add) box.insertAdjacentHTML("beforeend", add.map(line).join(""));
      else box.innerHTML = msgs.map(line).join("") || '<li class="mute empty-chat">Todavía no ha escrito nadie. Empieza tú.</li>';
      if (!add || near) box.scrollTop = box.scrollHeight;
      const last = msgs.at(-1)?.id || 0;
      if (last) localStorage.setItem(CHAT_SEEN, Math.max(last, +(localStorage.getItem(CHAT_SEEN) || 0)));
    };
    const fetchNew = async () => {
      if (mine !== visit || document.hidden) return;
      const add = await api("chat", { after: msgs.at(-1)?.id || 0 }).catch(() => []);
      if (mine !== visit || !add.length) return;
      if (!msgs.length) box.innerHTML = "";
      msgs = msgs.concat(add).slice(-cat.rules.chatList);
      draw(add);
    };
    draw();
    clearInterval(chatTimer);
    chatTimer = setInterval(() => (mine === visit ? fetchNew() : clearInterval(chatTimer)), 4000);
    form.onsubmit = (e) => {
      e.preventDefault();
      const text = form.text.value.trim();
      if (!text) return;
      busy(form.querySelector("button"), async () => {
        await api("say", { text });
        form.text.value = "";
        await fetchNew();
        box.scrollTop = box.scrollHeight;
        form.text.focus();
      });
    };
    form.text.focus();
  };
}

// ------------------------------------------------------------------ juegos

// El servidor elige cada pregunta, guarda la respuesta y mide el tiempo. Aquí solo se enseña
// la ronda y se manda lo que ha hecho el jugador: tocar este código no da puntos ni sobres.
const games = () => cat.rules.games;
const year = (y) => (y < 0 ? `${fmt(-y)} a. C.` : String(y));
// Carta sin su línea de origen, que es donde suele estar el año.
const blindCard = (c) => cardHtml(c, { tag: "div" }).replace(/<span class="meta">[\s\S]*?<\/span>/, "");
let gameTimer;

// Cuenta atrás (o hacia arriba si no hay límite) en el marcador de la ronda.
function countdown(el, seconds, onEnd) {
  clearInterval(gameTimer);
  const start = Date.now(), mine = visit;
  const tick = () => {
    if (mine !== visit || !el.isConnected) return clearInterval(gameTimer);
    const gone = (Date.now() - start) / 1000;
    if (!seconds) { el.textContent = `${Math.floor(gone / 60)}:${String(Math.floor(gone % 60)).padStart(2, "0")}`; return; }
    const left = Math.max(0, seconds - gone);
    el.style.setProperty("--left", left / seconds);
    el.textContent = `${Math.ceil(left)} s`;
    if (!left) { clearInterval(gameTimer); onEnd?.(); }
  };
  tick();
  gameTimer = setInterval(tick, 200);
}
const stopClock = () => { clearInterval(gameTimer); const t = $("#timer"); if (t) t.textContent = ""; };

async function prize(n) {
  if (!n) return "";
  await refreshMe();
  toast(`Has ganado ${plural(n, "sobre", "sobres")}.`);
  return ` Has ganado <b>${plural(n, "sobre", "sobres")}</b>.`;
}

const backToGames = () => go("/juegos");

async function gamesPage() {
  const s = await api("games");
  return () => {
    const g = games();
    const today = (won, text) => (won ? '<span class="won">Premio de hoy conseguido</span>' : `<span class="mute">${text}</span>`);
    show(`<section><h1>Juegos</h1>
      <p class="lead">Cada premio se gana una vez al día. Luego puedes seguir jugando para batir tu récord.</p>
      <div class="game-list">
        <article class="game"><h2>Cronología</h2>
          <p>Ordena ${g.chronoCards} cartas de la más antigua a la más moderna en ${g.chronoSeconds} segundos. Acierta ${g.chronoGoal} rondas seguidas y ganas ${plural(g.chronoReward, "sobre", "sobres")}.</p>
          <p class="num">Tu récord: ${plural(s.chrono.best, "ronda", "rondas")} seguidas</p>
          <p>${today(s.chrono.won, `Premio de hoy: ${plural(g.chronoReward, "sobre", "sobres")}`)}</p>
          <button class="btn main" data-game="chrono">Jugar a Cronología</button></article>
        <article class="game"><h2>Más alto o más bajo</h2>
          <p>¿La carta nueva es más antigua o más moderna que la anterior? Tienes ${g.hiloSeconds} segundos. Encadena ${g.hiloGoal} aciertos y ganas ${plural(g.hiloReward, "sobre", "sobres")}.</p>
          <p class="num">Tu récord: ${plural(s.hilo.best, "acierto", "aciertos")} seguidos</p>
          <p>${today(s.hilo.won, `Premio de hoy: ${plural(g.hiloReward, "sobre", "sobres")}`)}</p>
          <button class="btn main" data-game="hilo">Jugar a Más alto o más bajo</button></article>
        <article class="game"><h2>Puzle</h2>
          <p>Monta la foto de una persona de la colección, en ${g.puzzleSide * g.puzzleSide} piezas: matemáticos y gente de la ANEM. Ganas ${plural(g.puzzleReward, "sobre", "sobres")} al montarlo y otro si aciertas quién es entre tres nombres.</p>
          <p>${today(s.puzzle.won, `Premio de hoy por montarlo: ${plural(g.puzzleReward, "sobre", "sobres")}`)}</p>
          <p>${today(s.puzzle.named, `Premio de hoy por adivinarlo: ${plural(g.puzzleNameReward, "sobre", "sobres")}`)}</p>
          <button class="btn main" data-game="puzzle" ${s.puzzle.ready ? "" : "disabled"}>${s.puzzle.ready ? "Jugar al Puzle" : "El puzle llega pronto"}</button></article>
      </div></section>`, "Juegos");
    const play = { chrono: playChrono, hilo: playHilo, puzzle: playPuzzle };
    $$("[data-game]").forEach((b) => (b.onclick = () => busy(b, play[b.dataset.game])));
  };
}

function playHead(title, lead) {
  return `<div class="playhead"><h1>${title}</h1><span class="timer num" id="timer"></span></div><p class="lead" id="lead">${lead}</p>`;
}

async function playChrono() {
  const r = await api("chrono/round"), g = games();
  const cards = r.cards.map((id) => byId.get(id));
  let picked = [], done = false;
  show(`<section class="play">${playHead("Cronología", `Toca las cartas de la más antigua a la más moderna. Racha: <b class="num">${r.streak}</b> de ${g.chronoGoal}.`)}
    <div class="order-row" id="row">${cards.map((c) => `<button type="button" class="pick" data-id="${c.id}">${blindCard(c)}<span class="order num"></span></button>`).join("")}</div>
    <p class="actions" id="actions"><button class="btn main" id="check" disabled>Comprobar</button><button class="btn" id="leave">Volver a Juegos</button></p>
    <div id="result" aria-live="polite"></div></section>`, "Cronología");
  activate(main);
  const draw = () => {
    $$(".pick").forEach((b) => {
      const i = picked.indexOf(b.dataset.id);
      b.querySelector(".order").textContent = i < 0 ? "" : i + 1;
      b.classList.toggle("on", i >= 0);
    });
    $("#check").disabled = picked.length !== cards.length;
  };
  $$(".pick").forEach((b) => (b.onclick = () => {
    if (done) return;
    const id = b.dataset.id;
    picked = picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id];
    draw();
  }));
  $("#leave").onclick = () => { stopClock(); backToGames(); };
  const send = () => busy($("#check"), async () => {
    if (done) return;
    done = true;
    stopClock();
    const order = [...picked, ...r.cards.filter((id) => !picked.includes(id))];
    const a = await api("chrono/answer", { order });
    const won = await prize(a.reward);
    const head = a.ok ? `Correcto. Llevas <b class="num">${plural(a.streak, "ronda seguida", "rondas seguidas")}</b>.`
      : `${a.late ? "Se acabó el tiempo." : "No era ese orden."} ${a.streak ? `Tu racha se queda en <b class="num">${plural(a.streak, "ronda", "rondas")}</b>. ` : ""}Tu récord: ${plural(a.best, "ronda", "rondas")}.`;
    $("#lead").innerHTML = head + won;
    $("#row").innerHTML = a.order.map((id, i) => {
      const c = byId.get(id), right = order[i] === id;
      return `<div class="pick done ${right ? "right" : "wrong"}">${blindCard(c)}<p class="year num">${year(a.years[id])}</p><p class="mute small">${esc(c.meta)}</p></div>`;
    }).join("");
    $("#actions").innerHTML = `<button class="btn main" id="next">${a.ok ? "Siguiente ronda" : "Jugar otra vez"}</button><button class="btn" id="leave">Volver a Juegos</button>`;
    $("#next").onclick = (e) => busy(e.currentTarget, playChrono);
    $("#leave").onclick = backToGames;
    activate(main);
  });
  $("#check").onclick = send;
  countdown($("#timer"), r.seconds, send);
}

async function playHilo() {
  const r = await api("hilo/round"), g = games();
  const a = byId.get(r.a), b = byId.get(r.b);
  show(`<section class="play">${playHead("Más alto o más bajo", `¿«${esc(b.name)}» es más antigua o más moderna que «${esc(a.name)}»? Racha: <b class="num">${r.streak}</b> de ${g.hiloGoal}.`)}
    <div class="duel"><div>${blindCard(a)}<p class="year num">${year(r.year)}</p></div><span class="vs" aria-hidden="true">?</span>
      <div>${blindCard(b)}<p class="year num" id="yb">¿Año?</p></div></div>
    <p class="actions" id="actions"><button class="btn main" data-newer="0">Más antigua</button><button class="btn main" data-newer="1">Más moderna</button><button class="btn" id="leave">Volver a Juegos</button></p></section>`, "Más alto o más bajo");
  activate(main);
  let done = false;
  const send = (newer) => busy(null, async () => {
    if (done) return;
    done = true;
    stopClock();
    $$("[data-newer]").forEach((x) => (x.disabled = true));
    const res = await api("hilo/answer", { newer });
    const won = await prize(res.reward);
    $("#yb").textContent = year(res.year);
    const which = `«${esc(b.name)}» es de ${year(res.year)}`;
    $("#lead").innerHTML = (res.ok ? `Correcto: ${which}. Llevas <b class="num">${plural(res.streak, "acierto seguido", "aciertos seguidos")}</b>.`
      : `${res.late ? "Se acabó el tiempo" : "No"}: ${which}. ${res.streak ? `Tu racha se queda en <b class="num">${plural(res.streak, "acierto", "aciertos")}</b>. ` : ""}Tu récord: ${plural(res.best, "acierto", "aciertos")}.`) + won;
    $("#actions").innerHTML = `<button class="btn main" id="next">${res.ok ? "Siguiente" : "Jugar otra vez"}</button><button class="btn" id="leave">Volver a Juegos</button>`;
    $("#next").onclick = (e) => busy(e.currentTarget, playHilo);
    $("#leave").onclick = backToGames;
  });
  $$("[data-newer]").forEach((x) => (x.onclick = () => send(x.dataset.newer === "1")));
  $("#leave").onclick = () => { stopClock(); backToGames(); };
  countdown($("#timer"), r.seconds, () => send(false));
}

async function playPuzzle() {
  const r = await api("puzzle/start"), n = r.side, img = `img/puzle/${r.image}.webp`;
  const pieces = r.pieces.slice(), swaps = [];
  let sel = null, solved = false, hintTimer, hintMine = visit;
  show(`<section class="play">${playHead("Puzle", "Toca dos piezas para cambiarlas de sitio. Cuando esté montado, elige quién es entre tres nombres.")}
    <p class="left num" id="left" aria-live="polite"></p>
    <div class="puzzle" id="board" style="--n:${n}">${pieces.map((_, i) => `<button type="button" class="piece" aria-label="Pieza ${i + 1}"></button>`).join("")}</div>
    <div id="guess"></div>
    <p class="actions" id="actions"><button class="btn" id="leave">Volver a Juegos</button></p></section>`, "Puzle");
  const tiles = $$(".piece");
  const draw = () => tiles.forEach((el, i) => {
    const p = pieces[i];
    el.style.backgroundImage = `url(${img})`;
    el.style.backgroundPosition = `${((p % n) / (n - 1)) * 100}% ${(Math.floor(p / n) / (n - 1)) * 100}%`;
    el.classList.toggle("sel", sel === i);
  });
  // Cuántas piezas faltan. Si quedan 2 durante 20 segundos, se iluminan para que no te atasques.
  const wrong = () => pieces.reduce((m, p, k) => (p === k ? m : [...m, k]), []);
  const count = () => {
    const w = wrong(), left = $("#left");
    if (left) left.textContent = w.length ? `${plural(w.length, "pieza mal puesta", "piezas mal puestas")}` : "";
    if (w.length !== 2) { clearTimeout(hintTimer); hintTimer = null; tiles.forEach((el) => el.classList.remove("hint")); return; }
    if (hintTimer) return;
    hintTimer = setTimeout(() => {
      if (hintMine !== visit || solved) return;
      wrong().forEach((k) => tiles[k].classList.add("hint"));
    }, 20000);
  };
  const check = () => busy(null, async () => {
    const s = await api("puzzle/solve", { swaps });
    solved = true;
    stopClock();
    const won = await prize(s.reward);
    $("#board").classList.add("whole");
    const built = `Montado en ${plural(s.seconds, "segundo", "segundos")}.${won || " El sobre por montarlo ya lo ganaste hoy."}`;
    $("#lead").innerHTML = `${built} ¿Quién es? Tienes un intento y ${s.guessSeconds} segundos.`;
    $("#guess").innerHTML = `<div class="choices" role="group" aria-label="¿Quién es?">${s.options.map((id) =>
      `<button type="button" class="btn choice" data-pick="${esc(id)}">${esc(byId.get(id)?.name ?? id)}</button>`).join("")}</div>`;
    let sent = false;
    const guess = (pick) => busy(null, async () => {
      if (sent) return;
      sent = true;
      stopClock();
      $$("[data-pick]").forEach((b) => (b.disabled = true));
      const res = await api("puzzle/guess", { pick });
      const won2 = await prize(res.reward);
      const card = byId.get(res.id);
      $("#lead").innerHTML = `${built} ${res.ok ? `Correcto: es ${esc(res.name)}.` : `${pick ? "No. " : "Se acabó el tiempo. "}Era ${esc(res.name)}.`}${res.ok && !res.reward ? " El sobre por adivinarlo ya lo ganaste hoy." : won2}`;
      $$("[data-pick]").forEach((b) => b.classList.add(b.dataset.pick === res.id ? "right" : b.dataset.pick === pick ? "wrong" : "off"));
      if (card) $("#guess").insertAdjacentHTML("beforeend", `<div class="reveal">${cardHtml(card)}</div>`);
      $("#actions").innerHTML = `<button class="btn main" id="next">Otro puzle</button><button class="btn" id="leave">Volver a Juegos</button>`;
      $("#next").onclick = (e) => busy(e.currentTarget, playPuzzle);
      $("#leave").onclick = backToGames;
      activate(main);
    });
    $$("[data-pick]").forEach((b) => (b.onclick = () => guess(b.dataset.pick)));
    $("[data-pick]").focus();
    countdown($("#timer"), s.guessSeconds, () => guess(null));
  }).then(() => { if (!solved) $("#actions").insertAdjacentHTML("afterbegin", '<button class="btn main" id="retry">Comprobar</button>'); });
  tiles.forEach((el, i) => (el.onclick = () => {
    if (solved) return;
    if (sel === null) { sel = i; return draw(); }
    if (sel !== i && swaps.length < 600) {
      [pieces[sel], pieces[i]] = [pieces[i], pieces[sel]];
      swaps.push([sel, i]);
    }
    sel = null;
    draw();
    count();
    if (pieces.every((p, k) => p === k)) check();
  }));
  $("#actions").addEventListener("click", (e) => {
    if (e.target.id === "retry") { e.target.remove(); check(); }
  });
  $("#leave").onclick = () => { stopClock(); backToGames(); };
  draw();
  count();
  countdown($("#timer"), 0);
}

// ------------------------------------------------------------------ rutas

// Una página asíncrona devuelve la función que la pinta; así una respuesta
// lenta no sobrescribe la página a la que ya se ha ido el jugador.
const ROUTES = [
  [/^\/$/, home], [/^\/entrar$/, loginPage], [/^\/cartas$/, cardsPage], [/^\/clasificacion$/, leaderboardPage],
  [/^\/jugador\/([^/]+)$/, playerPage], [/^\/coleccion$/, collectionPage, true], [/^\/cuenta$/, account, true],
  [/^\/misiones$/, questsPage, true], [/^\/notas$/, notesPage], [/^\/intercambios$/, tradesPage, true], [/^\/mercado$/, marketPage, true], [/^\/chat$/, chatPage, true], [/^\/juegos$/, gamesPage, true], [/^\/intercambios\/([^/]+)$/, newTradePage, true],
];
let visit = 0;

// La página va detrás de # (…/GachaMath/#/cartas) porque GitHub Pages solo sirve archivos que existen.
function where() {
  try { return new URL(location.hash.slice(1) || "/", "http://x"); } catch { return new URL("http://x/"); }
}

async function route() {
  const id = ++visit, url = where();
  viewing = null;
  drawHeader();
  for (const [re, page, needsLogin] of ROUTES) {
    const match = url.pathname.match(re);
    if (!match) continue;
    if (needsLogin && !me) return loginPage();
    try {
      const draw = await page(match[1] && decodeURIComponent(match[1]), url.searchParams);
      if (id === visit && typeof draw === "function") draw();
      if (id === visit && !newsShown && unread() && url.pathname !== "/notas" && !$$("dialog").some((d) => d.open)) openNews();
    } catch (e) {
      if (id !== visit) return;
      if (e.status === 401) return loginPage();
      show(`<div class="empty"><h1>No se ha podido abrir</h1><br><p>${esc(e.message)}</p><a class="btn" href="#/">Volver al inicio</a></div>`);
    }
    return;
  }
  show('<div class="empty"><h1>Esta página no existe</h1><br><p>Puede que el enlace esté mal escrito.</p><a class="btn" href="#/">Volver al inicio</a></div>');
}

async function go(url) {
  history.pushState(null, "", "#" + url);
  await route();
  scrollTo(0, 0);
  main.focus({ preventScroll: true });
}

addEventListener("popstate", () => onBack() || route());
document.addEventListener("click", (e) => {
  const link = e.target.closest("a[href^='#']");
  if (link && !e.ctrlKey && !e.metaKey && !e.shiftKey && e.button === 0) {
    e.preventDefault();
    const href = link.getAttribute("href").slice(1);
    return href.startsWith("/") ? go(href) : $("#" + href).focus();
  }
  const card = e.target.closest("button[data-card]");
  if (card) return openDetail(card.dataset.card, "holo" in card.dataset);
  if (e.target.closest("[data-close]") || e.target.id === "detail") e.target.closest("dialog").close();
});

(async () => {
  try {
    const [cards, session] = await Promise.all([api("cards"), api("me").catch((e) => { if (e.status !== 401) throw e; return null; })]);
    cat = cards;
    byId = new Map(cat.cards.map((c) => [c.id, c]));
    // La base de datos puede ir una versión por detrás y usar aún el nombre antiguo.
    Object.entries(cat.renamed ?? {}).forEach(([before, now]) => byId.set(before, byId.get(now)));
    setMe(session);
    // Las fórmulas se escalan según su ancho, así que su tipografía debe estar lista.
    await Promise.all(["KaTeX_Main", "italic 1em KaTeX_Math", "KaTeX_AMS", "KaTeX_Size1", "KaTeX_Size2"]
      .map((f) => document.fonts.load(f.includes(" ") ? f : `1em ${f}`))).catch(() => {});
    route();
  } catch (e) {
    main.innerHTML = `<p class="empty">${esc(e.message)}</p>`;
  }
})();
