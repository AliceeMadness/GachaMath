// Habla con Supabase: cuentas (Auth) y reglas del juego (funciones gm_*).
// Aquí no se decide nada: cambiar este código no da cartas ni sobres.
import { SUPABASE_URL, SUPABASE_KEY, EMAIL_DOMAIN } from "./config.js";

const STORE = "gachamath.sesion";
const fail = (message, status) => Object.assign(new Error(message), { status });
const email = (name) => `${name.toLowerCase()}@${EMAIL_DOMAIN}`;

// ------------------------------------------------------------------ peticiones

async function send(method, path, body, token) {
  if (!SUPABASE_URL || !SUPABASE_KEY) throw fail("Las cuentas aún no están disponibles: falta conectar la web con Supabase.", 503);
  const headers = { apikey: SUPABASE_KEY, "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  let res;
  try {
    res = await fetch(SUPABASE_URL + path, { method, headers, body: body && JSON.stringify(body) });
  } catch {
    throw fail("No hay conexión con el servidor. Comprueba tu red y vuelve a intentarlo.", 0);
  }
  return { ok: res.ok, status: res.status, data: await res.json().catch(() => ({})) };
}

// «no-cache» pregunta si hay versión nueva: así el catálogo no se queda atrás al añadir cartas.
async function getJson(path) {
  const res = await fetch(path, { cache: "no-cache" }).catch(() => null);
  if (!res?.ok) throw fail("No se ha podido cargar. Comprueba tu red y vuelve a intentarlo.", res?.status || 0);
  return res.json();
}

// ------------------------------------------------------------------ sesión

const load = () => { try { return JSON.parse(localStorage.getItem(STORE)); } catch { return null; } };
const save = (s) => localStorage.setItem(STORE, JSON.stringify({
  access: s.access_token, refresh: s.refresh_token, until: Date.now() + s.expires_in * 1000,
}));
const forget = () => localStorage.removeItem(STORE);
const fresh = (s) => s && s.until - Date.now() > 60_000;
// Cada token de renovación sirve una vez: dos pestañas no deben usarlo a la vez.
const oneAtATime = (job) => (navigator.locks ? navigator.locks.request(STORE, job) : job());

async function token() {
  if (!load() || fresh(load())) return load()?.access;
  return oneAtATime(async () => {
    const session = load();
    if (!session || fresh(session)) return session?.access;
    const res = await send("POST", "/auth/v1/token?grant_type=refresh_token", { refresh_token: session.refresh });
    if (res.ok) save(res.data);
    else if (res.status < 500 && res.status !== 429) forget();
    else throw fail("El servicio de cuentas no responde. Prueba dentro de un momento.", 503);
    return load()?.access;
  });
}

function authError({ status, data }) {
  const code = data.error_code || data.code;
  if (code === "invalid_credentials") return fail("Usuario o contraseña incorrectos.", 401);
  if (code === "user_already_exists" || code === "email_exists") return fail("Ese nombre de usuario ya está cogido.", 409);
  if (code === "weak_password") return fail("Esa contraseña es demasiado fácil. Elige otra más larga.", 400);
  if (code === "same_password") return fail("La contraseña nueva es igual que la actual.", 400);
  if (status === 429) return fail("Demasiados intentos. Prueba dentro de unos minutos.", 429);
  if (code === "signup_disabled" || code === "email_provider_disabled") return fail("El registro está cerrado en este momento.", 403);
  console.error("Supabase Auth", status, code, data.msg || data.message);
  return fail("El servicio de cuentas ha fallado. Prueba dentro de un momento.", 503);
}

// ------------------------------------------------------------------ cuentas

// Igual que NAME_MAX en tools/reglas.py.
const NAME_MAX = 25;

const signIn = (name, password) => send("POST", "/auth/v1/token?grant_type=password", { email: email(name), password });

function checkPassword(password) {
  if (password.length < 8 || new TextEncoder().encode(password).length > 72) throw fail("La contraseña debe tener entre 8 y 72 caracteres.", 400);
}

async function register({ name, password }) {
  if (!new RegExp(`^[A-Za-z0-9_]{3,${NAME_MAX}}$`).test(name)) throw fail(`El usuario debe tener entre 3 y ${NAME_MAX} letras sin tilde, números o guiones bajos.`, 400);
  checkPassword(password);
  const res = await send("POST", "/auth/v1/signup", { email: email(name), password, data: { username: name } });
  if (!res.ok) throw authError(res);
  if (!res.data.access_token) {
    console.error("Supabase tiene activado «Confirm email»: hay que desactivarlo en Authentication > Sign In / Providers.");
    throw fail("El registro no está bien configurado. Avisa a quien lleva la web.", 503);
  }
  save(res.data);
  return rpc("me");
}

async function login({ name, password }) {
  const res = await signIn(name, password);
  if (!res.ok) throw authError(res);
  save(res.data);
  return rpc("me");
}

async function logout() {
  const session = load();
  forget();
  if (session) await send("POST", "/auth/v1/logout?scope=local", null, session.access).catch(() => {});
}

async function changePassword({ name, old, new: next }) {
  checkPassword(next);
  const check = await signIn(name, old);
  if (!check.ok) throw check.data.error_code === "invalid_credentials" ? fail("La contraseña actual no es correcta.", 403) : authError(check);
  const res = await send("PUT", "/auth/v1/user", { password: next, current_password: old }, check.data.access_token);
  if (!res.ok) throw authError(res);
  save(check.data);
  await send("POST", "/auth/v1/logout?scope=others", null, check.data.access_token).catch(() => {});
}

// ------------------------------------------------------------------ juego

async function rpc(name, args = {}) {
  const access = await token();
  const { ok, status, data } = await send("POST", "/rest/v1/rpc/gm_" + name, args, access);
  if (ok) return data;
  if (String(data.code).startsWith("PT")) {
    if (status === 401) forget();
    throw fail(data.message, status);
  }
  // Sin sesión, Supabase no deja llamar a la función; con una caducada, rechaza el token.
  if (status === 401 || (data.code === "42501" && !access)) {
    forget();
    throw fail("Inicia sesión para continuar.", 401);
  }
  console.error("Supabase", status, data.code, data.message);
  if (data.code === "PGRST202") throw fail("Falta instalar la base de datos del juego en Supabase.", 503);
  throw fail("Ha fallado el servidor. Vuelve a intentarlo.", status);
}

const ROUTES = {
  cards: () => getJson("data/cartas.json"),
  card: (q) => getJson(`data/explicaciones/${encodeURIComponent(q.id)}.json`),
  me: () => (load() ? rpc("me") : Promise.reject(fail("Inicia sesión para continuar.", 401))),
  player: (q) => rpc("player", { p_name: q.name }),
  names: (q) => rpc("names", { p_q: q.q }),
  leaderboard: (q) => rpc("leaderboard", { p_page: Math.min(1e6, parseInt(q.page, 10) || 1), p_q: q.q || "" }),
  quests: () => rpc("quests"),
  trades: () => rpc("trades"),
  open: () => rpc("open"),
  claim: (b) => rpc("claim", { p_id: b.id }),
  daily: () => rpc("daily"),
  upgrade: (b) => rpc("upgrade", { p_id: b.id }),
  "upgrade/all": () => rpc("upgrade_all"),
  market: () => rpc("market"),
  request: (b) => rpc("request", { p_id: b.id, p_holo: !!b.holo }),
  unrequest: (b) => rpc("unrequest", { p_id: b.id }),
  trade: (b) => rpc("trade", { p_to: b.to, p_give: b.give, p_want: b.want, p_note: b.note || null }),
  chat: (q) => rpc("chat", { p_after: q.after || 0 }),
  say: (b) => rpc("say", { p_text: b.text }),
  "trade/answer": (b) => rpc("answer", { p_id: b.id, p_accept: b.accept }),
  games: () => rpc("games"),
  "chrono/round": () => rpc("chrono_round"),
  "chrono/answer": (b) => rpc("chrono_answer", { p_order: b.order }),
  "hilo/round": () => rpc("hilo_round"),
  "hilo/answer": (b) => rpc("hilo_answer", { p_newer: b.newer }),
  "puzzle/start": () => rpc("puzzle_start"),
  "puzzle/solve": (b) => rpc("puzzle_solve", { p_swaps: b.swaps }),
  "puzzle/guess": (b) => rpc("puzzle_guess", { p_pick: b.pick ?? null }),
  register, login, logout, password: changePassword,
};

// api("player", { name }) devuelve los datos o lanza un error con .status
export const api = async (name, args = {}) => ROUTES[name](args);
