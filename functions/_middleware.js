// Login admin sederhana: password (DASH_PASSWORD, secret di Cloudflare) + cookie bertanda tangan (SESSION_SECRET).
// Gagal tertutup: bila salah satu belum diatur, semua akses ditolak.
const enc = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function sign(secret, msg) {
  const k = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", k, enc.encode(msg)));
}
function same(a, b) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
async function hashPw(s) { return hex(await crypto.subtle.digest("SHA-256", enc.encode(s))); }
const page = (msg = "") => new Response(`<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Masuk</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&display=swap" rel="stylesheet">
<style>
:root{--bg:#e9e9ee;--app:#f6f6f9;--card:#fff;--card2:#f0f0f5;--ink:#1d1d24;--mute:#6f6f7c;--line:#e1e1e8;--lav:#aaa6f5;--lavink:#2a2858;--org:#ee8f6c;--bad:#c23b32;color-scheme:light}
@media(prefers-color-scheme:dark){:root{--bg:#8b8d98;--app:#1f1f23;--card:#2a2a30;--card2:#33333a;--ink:#f4f4f7;--mute:#8d8d99;--line:#3a3a42;--bad:#f58a82;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;padding:20px;background:var(--bg);color:var(--ink);font:14px/1.5 "DM Sans",system-ui,sans-serif}
.app{width:min(880px,100%);display:grid;grid-template-columns:1fr 1fr;background:var(--app);border-radius:26px;overflow:hidden}
.hero{background:var(--lav);color:var(--lavink);padding:32px;display:flex;flex-direction:column;justify-content:space-between;gap:28px;min-height:360px}
.brand{font-weight:700;letter-spacing:.14em;font-size:13px;display:flex;gap:8px;align-items:center}
.brand i{width:18px;height:18px;border-radius:6px;background:#fff;display:inline-block}
.hero h1{margin:0;font:700 30px/1.15 "DM Sans",sans-serif;letter-spacing:-.02em;text-wrap:balance}
.hero p{margin:10px 0 0;font-size:13.5px;opacity:.8;max-width:34ch}
.hero ul{margin:0;padding:0;list-style:none;display:grid;gap:6px;font-size:13px;font-weight:500}
.hero li:before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--lavink);margin-right:10px;opacity:.6}
form{padding:32px;display:flex;flex-direction:column;justify-content:center;gap:6px}
h2{margin:0 0 4px;font:700 20px "DM Sans",sans-serif}
.s{color:var(--mute);margin:0 0 18px;font-size:13px}
label{font-size:12px;font-weight:600;color:var(--mute)}
input{width:100%;font:inherit;padding:12px 14px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);margin:6px 0 10px}
input:focus{outline:2px solid var(--lav);outline-offset:1px;border-color:transparent}
button{font:inherit;font-weight:700;border:0;border-radius:12px;padding:13px;cursor:pointer;background:var(--lav);color:var(--lavink)}
button:hover{filter:brightness(1.07)}
.e{color:var(--bad);font-size:13px;min-height:20px;margin-bottom:4px}
@media(max-width:700px){body{padding:0;place-items:stretch}.app{grid-template-columns:1fr;border-radius:0;min-height:100vh}.hero{min-height:0;padding:24px}.hero ul{display:none}form{padding:24px}}
</style>
<div class="app"><section class="hero"><div class="brand"><i></i><span><b>Drack Media</b><br><small style="font-weight:500;opacity:.75">PT. Drack Things Indonesia</small></span></div><div><h1>Ruang kendali tayang</h1><p>Pantau Drack Bercerita dan Kokoh Klepon, setujui naskah, dan lihat jadwal tayang.</p></div><ul><li>Subscriber dan tayangan 7 hari</li><li>Antrean dan jadwal tayang</li><li>Setujui atau tolak naskah</li></ul></section>
<form method="post" action="/login"><h2>Masuk</h2><p class="s">Khusus admin.</p><label for="pw">Password</label><input id="pw" type="password" name="password" autocomplete="current-password" autofocus required><div class="e" role="alert">${msg}</div><button>Masuk</button></form></div></html>`,
  { status: msg ? 401 : 200, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });

export async function onRequest({ request, env, next }) {
  const url = new URL(request.url);
  if (!env.DASH_PASSWORD || !env.SESSION_SECRET) return new Response("Login belum dikonfigurasi", { status: 503 });
  if (url.pathname === "/login" && request.method === "POST") {
    const f = await request.formData();
    const ok = same(await hashPw(String(f.get("password") || "")), await hashPw(env.DASH_PASSWORD));
    if (!ok) { await new Promise(r => setTimeout(r, 1200)); return page("Password salah."); }
    const exp = Date.now() + 7 * 864e5, tok = exp + "." + await sign(env.SESSION_SECRET, String(exp));
    return new Response(null, { status: 303, headers: { location: "/", "set-cookie": `dash=${tok}; Path=/; Max-Age=${7 * 86400}; HttpOnly; Secure; SameSite=Strict` } });
  }
  const m = (request.headers.get("cookie") || "").match(/(?:^|;\s*)dash=(\d+)\.([0-9a-f]+)/);
  if (m && Number(m[1]) > Date.now() && same(m[2], await sign(env.SESSION_SECRET, m[1]))) {
    if (url.pathname === "/login") return Response.redirect(url.origin + "/", 303);
    return next();
  }
  if (url.pathname.startsWith("/api/")) return new Response(JSON.stringify({ error: "Belum login" }), { status: 401, headers: { "content-type": "application/json" } });
  return page();
}
