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
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;font:15px system-ui,sans-serif;color:#fff;background:#0d1030 radial-gradient(60vmax 60vmax at 10% 5%,#5b3df0aa,transparent 60%),radial-gradient(55vmax 55vmax at 95% 15%,#06b6d4aa,transparent 60%),radial-gradient(60vmax 60vmax at 70% 100%,#ec4899aa,transparent 60%)}
form{width:min(360px,90vw);padding:28px;border-radius:24px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);box-shadow:0 14px 44px #0006}
h1{margin:0 0 4px;font-size:22px}p{margin:0 0 16px;color:#cfd6f5;font-size:13px}input,button{width:100%;font:inherit;padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.35);margin-bottom:10px}
input{background:rgba(255,255,255,.15);color:#fff}button{cursor:pointer;font-weight:700;color:#fff;background:linear-gradient(135deg,#7c5cff,#ec4899);border-color:#fff6}.e{color:#ffb4bd;font-size:13px;min-height:18px}</style>
<form method="post" action="/login"><h1>Pusat Kendali Konten</h1><p>Khusus admin.</p><input type="password" name="password" placeholder="Password" autofocus required><div class="e">${msg}</div><button>Masuk</button></form></html>`,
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
