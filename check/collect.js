/* Refresh check/evidence.json for every pick at once (once a year, or after big list changes). Needs Claude in Chrome's javascript tool.
   For a few new picks use the cloud browser instead: check/README.md.
   Paste HELPERS plus the block for that site into a tab ON that site. Read results out with GRID + check/read_grid.py. */

// ===== HELPERS (every tab)
const sl = ms => new Promise(r => setTimeout(r, ms));
const J = async (u, tries = 6) => { for (let i = 0; i < tries; i++) { try { const r = await fetch(u); if (r.ok) return await r.json(); if (r.status === 404) return null } catch (e) {} await sl(3000 + i * 3000) } (window.LOG ||= []).push('failed ' + u.slice(0, 140)); return null };
const nz = s => s.replace(/[™®]/g, '').normalize('NFKD').replace(/[^\w\s]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
const near = (a, t) => { a = nz(a); t = nz(t); return a === t || a.startsWith(t + ' ') || t.startsWith(a + ' ') };
window.GRID = async (obj, part) => { // draws data as black and white squares: await GRID(data, 0), screenshot, GRID(data, 1), ... it returns [size, parts, ...]
  const raw = new TextEncoder().encode(JSON.stringify(obj)), z = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer());
  document.documentElement.style.overflow = 'hidden'; const W = innerWidth, H = innerHeight, GW = (W - 16) / 4 | 0, GH = (H - 16) / 4 | 0, cap = (GW * GH >> 3) - 12, n = Math.ceil(z.length / cap), p = z.slice(part * cap, part * cap + cap);
  let c, crc = -1; for (const b of p) { c = (crc ^ b) & 255; for (let k = 0; k < 8; k++) c = c & 1 ? c >>> 1 ^ 0xEDB88320 : c >>> 1; crc = crc >>> 8 ^ c } crc = (crc ^ -1) >>> 0;
  const b = new Uint8Array(12 + p.length), d = new DataView(b.buffer); d.setUint32(0, z.length); b[4] = part; b[5] = n; d.setUint16(6, p.length); d.setUint32(8, crc); b.set(p, 12);
  let v = document.getElementById('gridx'); if (!v) { v = document.createElement('canvas'); v.id = 'gridx'; v.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;background:#fff'; document.documentElement.append(v) }
  const r = devicePixelRatio; v.width = W * r; v.height = H * r; v.style.width = W + 'px'; v.style.height = H + 'px'; const x = v.getContext('2d'); x.scale(r, r); x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); x.fillStyle = '#000';
  for (let i = 0; i < b.length * 8; i++) if (b[i >> 3] >> (7 - i % 8) & 1) x.fillRect(8 + i % GW * 4, 8 + (i / GW | 0) * 4, 4, 4); return [z.length, n, W, H] };

// ===== TAB 1: https://alvinyu20.github.io/AlvinRecs/ (Wikipedia, Wikidata, TVmaze, App Store; about 8 minutes)
// save GRID(EV) as wiki.json and GRID(APP) as app.json
window.EV = { g: {}, m: {}, t: {} }; window.APP = {}; window.DONE = {};
const uniq = ls => { const s = new Map(); ls.forEach(l => DATA[l].forEach(p => s.has(p.t) || s.set(p.t, p))); return [...s.values()] };
const field = (t, n) => { const m = t.match(new RegExp('\\n\\s*\\|\\s*' + n + '\\s*=([\\s\\S]*?)(?=\\n\\s*\\|\\s*[a-z_ ]+\\s*=|\\n\\}\\})', 'i')); return m ? m[1] : '' };
const PL = [['Switch 2', /switch 2/i], ['Switch', /nintendo switch(?! 2)|\bswitch\b(?! 2)/i], ['iOS', /\bios\b|iphone|ipad|apple arcade/i], ['Android', /android/i], ['PC', /windows|ms-dos/i], ['Mac', /mac ?os|os x/i], ['PS5', /playstation 5|ps5/i], ['PS4', /playstation 4|ps4/i], ['PS3', /playstation 3|ps3/i], ['Vita', /vita/i], ['Xbox', /xbox/i], ['3DS', /3ds/i], ['Wii U', /wii u/i]];
const q2 = { Q19610114: 'Switch', Q48493: 'iOS', Q1406: 'PC', Q14116: 'Mac', Q94: 'Android', Q5014725: 'PS4', Q63184502: 'PS5', Q13361286: 'Xbox', Q64513817: 'Xbox', Q10683: 'PS3', Q188808: 'Vita' };
const yrs = s => [...new Set((s.replace(/<ref[\s\S]*?(<\/ref>|\/>)/g, ' ').match(/\b(19[6-9]\d|20[0-3]\d)\b/g) || []).map(Number))].sort();
const val = (e, p) => ((e && e.claims && e.claims[p]) || []).map(c => c.mainsnak.datavalue && c.mainsnak.datavalue.value).filter(Boolean);
(async () => { const G = uniq(['switch', 'ios', 'other']), T = [...new Set([...G, ...DATA.movies].map(p => p.wiki).filter(w => typeof w === 'string'))], W = {}, Q = {};
  for (let i = 0; i < T.length; i += 40) { const b = T.slice(i, i + 40), j = await J('https://en.wikipedia.org/w/api.php?action=query&redirects=1&prop=revisions|pageprops&rvprop=content&rvslots=main&rvsection=0&ppprop=wikibase_item&format=json&formatversion=2&origin=*&titles=' + encodeURIComponent(b.join('|'))); if (!j) continue;
    const map = {}, pg = {}; (j.query.normalized || []).concat(j.query.redirects || []).forEach(x => map[x.from] = x.to); j.query.pages.forEach(p => pg[p.title] = p); b.forEach(t => { let x = t; for (let k = 0; k < 4 && map[x]; k++) x = map[x]; const p = pg[x]; if (p && !p.missing && p.revisions) W[t] = { t: x, q: (p.pageprops || {}).wikibase_item, c: p.revisions[0].slots.main.content } }); await sl(700) }
  const ids = [...new Set(Object.values(W).map(x => x.q).filter(Boolean))]; for (let i = 0; i < ids.length; i += 45) { const j = await J('https://www.wikidata.org/w/api.php?action=wbgetentities&props=claims&format=json&origin=*&ids=' + ids.slice(i, i + 45).join('|')); if (j) Object.assign(Q, j.entities); await sl(700) }
  const dates = e => [...new Set(val(e, 'P577').map(v => +v.time.slice(1, 5)))].sort();
  for (const p of G) { const w = W[p.wiki]; EV.g[p.t] = w ? [w.t, PL.filter(x => x[1].test(field(w.c, 'platforms?'))).map(x => x[0]), yrs(field(w.c, 'released')), [...new Set(val(Q[w.q], 'P400').map(v => q2[v.id] || v.id))], dates(Q[w.q])] : [p.wiki || '', [], [], [], []] }
  for (const p of DATA.movies) { const w = W[p.wiki]; EV.m[p.t] = w ? [w.t, yrs(field(w.c, 'released')), dates(Q[w.q]), []] : [p.wiki || '', [], [], []] } DONE.wiki = 1 })();
(async () => { const today = new Date().toISOString().slice(0, 10); for (const p of DATA.tv) { const j = await J('https://api.tvmaze.com/shows/' + p.px.m + '?embed=seasons'); if (j) { const s = j._embedded.seasons, out = s.filter(x => x.premiereDate && x.premiereDate <= today).length; EV.t[p.t] = [j.name, j.id, +(j.premiered || '0').slice(0, 4), out, s.length - out, ((j.network || j.webChannel || {}).country || {}).name || (j.webChannel || {}).name || '', j.status] } await sl(560) } DONE.tv = 1 })();
(async () => { for (const p of uniq(['ios', 'other'])) { for (const [e, only] of [['software', 0], ['iPadSoftware', 1]]) { const j = await J('https://itunes.apple.com/search?country=us&limit=10&entity=' + e + '&term=' + encodeURIComponent(p.t)); await sl(3300); const r = (j ? j.results : []).filter(x => near(x.trackName, p.t)).sort((a, b) => (nz(b.trackName) === nz(p.t)) - (nz(a.trackName) === nz(p.t)));
    APP[p.t] = r.slice(0, 2).map(x => [x.trackId, x.trackName.slice(0, 50), +x.releaseDate.slice(0, 4), (x.sellerName || '').slice(0, 30), ...(only ? ['iPad'] : [])]); if (r.length || p.plat !== 'ios') break } } DONE.app = 1 })();   // iPad-only games are missing from the normal search

// ===== TAB 2: https://www.nintendo.com/en-gb/Search/Search-299117.html (save GRID(EN) as eshop.json)
window.EN = {}; (async () => { const D = await fetch('https://alvinyu20.github.io/AlvinRecs/data/all_ranked.json').then(r => r.json()), today = new Date().toISOString().slice(0, 10);
  for (const t of new Set([...D.switch, ...D.other, ...D.ios].map(p => p.t))) { const j = await J('https://searching.nintendo-europe.com/en/select?fq=type:GAME&rows=12&start=0&wt=json&q=' + encodeURIComponent(t.replace(/[:"!()]/g, ' ')));
    EN[t] = (j ? j.response.docs : []).filter(d => near(d.title, t)).map(d => { const day = ((d.dates_released_dts || ['0000'])[0]).slice(0, 10); return [d.title, (d.system_names_txt || []).join('+'), +day.slice(0, 4), ...(day > today ? [day] : [])] }).sort((a, b) => (nz(b[0]) === nz(t)) - (nz(a[0]) === nz(t))).slice(0, 4); await sl(350) } window.ND = 1 })();

// ===== TAB 3: https://store.steampowered.com/about/ (save GRID(ST) as steam.json). It can't load our files, so paste the app ids from data/images.json
window.ST = {}; const Y = t => t ? new Date(t * 1000).getUTCFullYear() : 0; const ids = [/* app ids */];
for (let i = 0; i < ids.length; i += 50) { const q = { ids: ids.slice(i, i + 50).map(a => ({ appid: a })), context: { language: 'english', country_code: 'US' }, data_request: { include_release: true } }; const r = await J('https://api.steampowered.com/IStoreBrowseService/GetItems/v1?input_json=' + encodeURIComponent(JSON.stringify(q))); r.response.store_items.forEach(x => ST[x.appid] = [x.name, Y(x.release?.steam_release_date), Y(x.release?.original_release_date), x.type]) }

// ===== TAB 4: https://en.boardgamearena.com/gamepanel?game=hive (save GRID(CAT) as bga.json: 0 public, 1 beta)
window.CAT = {}; for (const m of [...document.scripts].map(s => s.textContent).join('\n').matchAll(/"display_name_en":"((?:[^"\\]|\\.)*)","version":"[^"]*","status":"(\w+)"/g)) CAT[JSON.parse('"' + m[1] + '"')] = m[2] === 'public' ? 0 : 1;
