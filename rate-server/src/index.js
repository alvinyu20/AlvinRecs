// Keeps the ratings Alvin gives with the Rate button on his site. Anyone may read them (his ratings are public there anyway).
// It also looks up where movies and shows stream, because the TMDB token lives here and nowhere else. Only the few lookups in TMDB_OK, and at most LOOKUPS a day.
// "sent" is the score he has copied to IMDb or BoardGameGeek by hand, so the page can list what's left to copy.
// Writing needs the PIN, which is checked here and never in the page. A right PIN gives that phone or computer a pass, so he types it once per device.
import { DurableObject } from "cloudflare:workers";
const SITE = "https://alvinyu20.github.io", KINDS = ["games", "movies", "tv", "board", "travel"];
const TRIES = 5, WAIT = 15 * 60e3, DAY = 864e5, DAILY = 40;   // 5 wrong PINs from one address: wait 15 minutes. 40 a day from everyone together: new devices wait a day
const TMDB_OK = /^\/(find\/tt\d{5,10}|search\/(movie|tv)|(movie|tv)\/\d{1,9}(\/watch\/providers|\/external_ids)?)$/, ASK = ["query", "year", "first_air_date_year", "external_source"], LOOKUPS = 6000;
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
const hash = async s => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
const answer = (d, status, origin) => new Response(JSON.stringify(d), { status, headers: { "content-type": "application/json", "cache-control": "no-store", "access-control-allow-origin": origin, "access-control-allow-headers": "content-type", "access-control-allow-methods": "GET, POST", vary: "origin" } });

export default {
  async fetch(req, env) {
    const path = new URL(req.url).pathname, from = req.headers.get("origin");
    if (path === "/ratings" && req.method === "GET") return answer({ ratings: await store(env).list() }, 200, "*");
    if (path.startsWith("/tmdb/") && req.method === "GET") return tmdb(new URL(req.url), env);
    if (path !== "/rate" && path !== "/sent") return answer({ error: "not found" }, 404, "*");
    if (req.method === "OPTIONS") return answer({}, 200, SITE);
    if (req.method !== "POST" || from !== SITE) return answer({ error: "not allowed" }, 403, SITE);
    if (String(env.PIN || "").length < 6) return answer({ error: "no pin set" }, 503, SITE);
    const text = await req.text(); let x; try { x = JSON.parse(text.length < 2000 ? text : ""); } catch { return answer({ error: "bad request" }, 400, SITE); }
    const ok = x && KINDS.includes(x.rk) && typeof x.t === "string" && x.t.length > 0 && x.t.length <= 200 && (x.v === null || (x.rk === "travel" ? typeof x.v === "string" && /^[SABCDF]$/.test(x.v) : Number.isInteger(x.v) && x.v >= 1 && x.v <= 10));
    const more = x => (x.y === undefined || x.y === null || Number.isInteger(x.y) && x.y > 1800 && x.y < 2100) && (x.id === undefined || typeof x.id === "string" && /^(tt\d{5,10}|\d{1,8}|)$/.test(x.id));      // the year, and the IMDb or BoardGameGeek id
    if (!ok || !more(x)) return answer({ error: "bad request" }, 400, SITE);
    const pin = await hash("alvinrecs:" + env.PIN), r = await store(env).write(path.slice(1), { rk: x.rk, t: x.t, v: x.v, y: x.y ?? null, id: x.id || null }, String(x.pass || ""), typeof x.pin === "string" ? await hash("alvinrecs:" + x.pin) : "", pin, req.headers.get("cf-connecting-ip") || "?");
    return answer(r, r.error ? (r.error === "wait" ? 429 : 401) : 200, SITE);
  },
};
async function tmdb(url, env) {
  const path = url.pathname.slice(5), to = new URL("https://api.themoviedb.org/3" + path);
  if (!TMDB_OK.test(path)) return answer({ error: "not found" }, 404, "*");
  if (!env.TMDB_TOKEN) return answer({ error: "no tmdb token set" }, 503, "*");
  for (const k of ASK) if (url.searchParams.has(k)) to.searchParams.set(k, url.searchParams.get(k).slice(0, 200));
  if (!await store(env).lookup(LOOKUPS)) return answer({ error: "enough for today" }, 429, "*");
  const r = await fetch(to, { headers: { authorization: "Bearer " + env.TMDB_TOKEN.trim(), accept: "application/json" }, cf: { cacheEverything: true, cacheTtlByStatus: { "200-299": 43200, "300-599": 0 } } });
  return answer(await r.json().catch(() => ({ error: "tmdb" })), r.status, "*");
}
const store = env => env.STORE.get(env.STORE.idFromName("alvin"));

export class Store extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.q = (s, ...a) => ctx.storage.sql.exec(s, ...a).toArray();
    this.q("CREATE TABLE IF NOT EXISTS ratings (rk TEXT, t TEXT, v TEXT, at TEXT, ms INTEGER, PRIMARY KEY (rk, t))");
    const has = this.q("PRAGMA table_info(ratings)").map(c => c.name); for (const [c, type] of [["y", "INTEGER"], ["id", "TEXT"], ["sent", "TEXT"]]) if (!has.includes(c)) this.q(`ALTER TABLE ratings ADD COLUMN ${c} ${type}`);      // added December 28, 2026
    this.q("CREATE TABLE IF NOT EXISTS passes (pass TEXT PRIMARY KEY, pin TEXT)");      // hashes only. A pass stops working when the PIN changes
    this.q("CREATE TABLE IF NOT EXISTS wrong (ip TEXT, ms INTEGER)");
    this.q("CREATE TABLE IF NOT EXISTS used (day TEXT PRIMARY KEY, n INTEGER)");
  }
  lookup(max) { // counts today's TMDB lookups
    const day = new Date().toISOString().slice(0, 10); this.q("DELETE FROM used WHERE day <> ?", day); this.q("INSERT INTO used VALUES (?, 1) ON CONFLICT (day) DO UPDATE SET n = n + 1", day);
    return this.q("SELECT n FROM used")[0].n <= max;
  }
  list() { return this.q("SELECT rk, t, v, at, y, id, sent FROM ratings ORDER BY ms DESC").map(({ y, id, sent, ...r }) => ({ ...r, v: r.rk === "travel" ? r.v : +r.v, ...(y ? { y } : {}), ...(id ? { id } : {}), ...(sent ? { sent: r.rk === "travel" ? sent : +sent } : {}) })); }
  async write(what, x, pass, pin, right, ip) {
    const now = Date.now(); let give;
    if (!pass || !this.q("SELECT 1 FROM passes WHERE pass = ? AND pin = ?", await hash(pass), right).length) {
      if (!pin) return { error: "pin" };
      this.q("DELETE FROM wrong WHERE ms < ?", now - DAY);
      const mine = this.q("SELECT COUNT(*) n FROM wrong WHERE ip = ? AND ms > ?", ip, now - WAIT)[0].n, all = this.q("SELECT COUNT(*) n FROM wrong")[0].n;
      if (mine >= TRIES || all >= DAILY) return { error: "wait", minutes: mine >= TRIES ? WAIT / 60e3 : 1440 };
      if (pin !== right) { this.q("INSERT INTO wrong VALUES (?, ?)", ip, now); return { error: "wrong", left: TRIES - mine - 1 }; }
      give = hex(crypto.getRandomValues(new Uint8Array(24))); this.q("INSERT INTO passes VALUES (?, ?)", await hash(give), right); this.q("DELETE FROM wrong WHERE ip = ?", ip);
      this.q("DELETE FROM passes WHERE pin <> ?", right);
    }
    if (what === "sent") this.q("UPDATE ratings SET sent = ? WHERE rk = ? AND t = ?", x.v === null ? null : String(x.v), x.rk, x.t);
    else if (x.v === null) this.q("DELETE FROM ratings WHERE rk = ? AND t = ?", x.rk, x.t);
    else {
      if (this.q("SELECT COUNT(*) n FROM ratings")[0].n >= 5000) return { error: "full" };
      this.q("INSERT INTO ratings (rk, t, v, at, ms, y, id) VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT (rk, t) DO UPDATE SET v = excluded.v, at = excluded.at, ms = excluded.ms, y = COALESCE(excluded.y, y), id = COALESCE(excluded.id, id)", x.rk, x.t, String(x.v), new Date(now).toLocaleDateString("en-CA", { timeZone: "America/Los_Angeles" }), now, x.y, x.id);
    }
    return { ok: true, ratings: this.list(), ...(give ? { pass: give } : {}) };
  }
}
