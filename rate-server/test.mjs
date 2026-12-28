// node test.mjs http://localhost:8787    against "npx wrangler dev --var PIN:test-pin-123" with an empty store (delete .wrangler first)
const U = process.argv[2], S = "https://alvinyu20.github.io"; let n = 0;
const eq = (a, b, w) => { n++; if (JSON.stringify(a) !== JSON.stringify(b)) { console.error("FAILED", w, a, "expected", b); process.exit(1); } };
const post = async (x, origin = S, path = "/rate") => { const r = await fetch(U + path, { method: "POST", headers: { origin, "content-type": "application/json" }, body: typeof x === "string" ? x : JSON.stringify(x) }); return [r.status, await r.json()]; };
const list = async () => (await (await fetch(U + "/ratings")).json()).ratings, one = { rk: "games", t: "Test Game", v: 8 };
eq(await list(), [], "starts empty"); eq((await post(one))[1], { error: "pin" }, "no pin"); eq(await list(), [], "nothing saved without a pin");
eq(await post({ ...one, pin: "nope" }), [401, { error: "wrong", left: 4 }], "wrong pin"); eq((await post({ ...one, pin: "test-pin-123" }, "https://evil.example"))[0], 403, "another site");
for (const bad of [{ ...one, v: 11 }, { ...one, v: "8" }, { ...one, rk: "x" }, { rk: "travel", t: "Rome", v: 8 }, { ...one, t: "" }, { ...one, t: "x".repeat(300) }, { ...one, v: undefined }]) eq((await post({ ...bad, pin: "test-pin-123" }))[0], 400, "bad input " + JSON.stringify(bad).slice(0, 60));
eq((await post("{bad"))[0], 400, "not json"); const [s, a] = await post({ ...one, pin: "test-pin-123" }); eq([s, a.ok, a.pass.length, a.ratings.length, a.ratings[0].v, /^\d{4}-\d\d-\d\d$/.test(a.ratings[0].at)], [200, true, 48, 1, 8, true], "right pin saves");
eq((await post({ ...one, v: 9, pass: a.pass }))[1].ratings.map(r => r.v), [9], "the pass works, and a new rating replaces the old"); eq((await post({ rk: "travel", t: "Rome", v: "A", pass: a.pass }))[1].ratings.map(r => r.v), ["A", 9], "newest first");
for (let i = 4; i >= 0; i--) eq((await post({ ...one, pin: "guess" + i }))[1].left, i, "tries left"); eq((await post({ ...one, pin: "test-pin-123" })), [429, { error: "wait", minutes: 15 }], "locked, even with the right pin");
eq((await post({ ...one, v: null, pass: a.pass }))[1].ratings.length, 1, "a known device still works, and null removes"); eq((await post({ ...one, pass: "0".repeat(48) }))[1].error, "pin", "a made-up pass"); eq((await fetch(U + "/")).status, 404, "nothing else there");
// titles that aren't on the site carry a year and an id, and "sent" remembers which score he copied to IMDb or BoardGameGeek
const film = { rk: "movies", t: "New Film", pass: a.pass }, get = async t => (await list()).find(r => r.t === t), strip = r => { const { at, ...x } = r; return x; };
for (const bad of [{ id: "x" }, { id: "tt1" }, { y: 20 }, { y: "2020" }, { id: 5 }]) eq((await post({ ...film, v: 7, ...bad }))[0], 400, "bad extra " + JSON.stringify(bad));
await post({ ...film, v: 7, y: 2020, id: "tt1234567" }); eq(strip(await get("New Film")), { rk: "movies", t: "New Film", v: 7, y: 2020, id: "tt1234567" }, "year and id");
eq((await post({ rk: "movies", t: "New Film", v: 7 }, S, "/sent"))[1].error, "pin", "ticking needs the pin"); eq((await post({ ...film, v: 7 }, S, "/sent"))[1].ratings[0].sent, 7, "ticked");
await post({ ...film, v: 9 }); eq(strip(await get("New Film")), { rk: "movies", t: "New Film", v: 9, y: 2020, id: "tt1234567", sent: 7 }, "a new score keeps the rest, and the old tick shows it's out of date");
await post({ ...film, v: null }, S, "/sent"); eq((await get("New Film")).sent, undefined, "unticked"); eq((await post({ ...film, t: "Unknown", v: 5 }, S, "/sent"))[1].ratings.length, 2, "ticking something he hasn't rated saves nothing");
const st = async p => (await fetch(U + "/tmdb" + p)).status; // without a token: known lookups say so, everything else doesn't exist
for (const p of ["/find/tt0317248?external_source=imdb_id", "/search/tv?query=x", "/movie/598/watch/providers", "/tv/1/external_ids"]) eq(await st(p), 503, p);
for (const p of ["/account", "/movie/598/rating", "/movie/598/watch/providers/../../../account", "/find/nm0000001", "/authentication/token/new"]) eq(await st(p), 404, p);
console.log(n + " checks passed");
