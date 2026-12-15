// Tanda "sudah tayang" dan tautan postingan, disimpan di marks.json (repo funfact-shorts).
// Login dijaga functions/_middleware.js. Env: GITHUB_TOKEN (Contents: write), GITHUB_REPO, GITHUB_BRANCH.
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const repoOf = env => env.GITHUB_REPO || "kelvinc997z-tech/funfact-shorts";
const hdr = env => ({ authorization: "Bearer " + env.GITHUB_TOKEN, "user-agent": "dash", accept: "application/vnd.github+json" });
const api = (env, o = {}) => fetch(`https://api.github.com/repos/${repoOf(env)}/contents/marks.json?ref=${env.GITHUB_BRANCH || "main"}`, { ...o, headers: { ...hdr(env), ...(o.headers || {}) } });
const OKURL = /^https:\/\/(www\.|m\.)?(youtube\.com|youtu\.be|instagram\.com)\/[^\s]*$/i;
const OKID = /^(drack-[a-z0-9-]+|\d{4}-\d{2}-\d{2}-[a-z0-9-]+|ig:\d{4}-\d{2}-\d{2}:[a-z-]+)$/;

async function read(env) {
  const r = await api(env);
  if (r.status === 404) return { map: {}, sha: null };
  if (!r.ok) throw new Error("GitHub " + r.status);
  const f = await r.json();
  const txt = new TextDecoder().decode(Uint8Array.from(atob(f.content.replace(/\n/g, "")), c => c.charCodeAt(0)));
  let map = {}; try { map = JSON.parse(txt) || {}; } catch {}
  return { map, sha: f.sha };
}

export async function onRequestGet({ env }) {
  try {
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 501);
    return json((await read(env)).map);
  } catch (e) { return json({ error: String(e.message || e) }, 502); }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 501);
    let b; try { b = await request.json(); } catch { return json({ error: "Body tidak valid" }, 400); }
    const id = String(b.id || ""), done = b.done !== false, url = String(b.url || "").trim();
    if (!OKID.test(id)) return json({ error: "ID tidak valid" }, 400);
    if (url && !OKURL.test(url)) return json({ error: "Tautan harus dari youtube.com, youtu.be, atau instagram.com (https)" }, 400);
    for (let n = 0; n < 2; n++) {
      const { map, sha } = await read(env);
      if (done) map[id] = { at: new Date().toISOString(), ...(url ? { url } : {}) }; else delete map[id];
      const bytes = new TextEncoder().encode(JSON.stringify(map, null, 1) + "\n"); let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
      const put = await api(env, { method: "PUT", body: JSON.stringify({ message: (done ? "Tandai sudah tayang " : "Batalkan tanda tayang ") + id + " dari dasbor", content: btoa(bin), ...(sha ? { sha } : {}), branch: env.GITHUB_BRANCH || "main" }) });
      if (put.ok) return json({ ok: true, marks: map });
      if (put.status !== 409 && put.status !== 422) return json({ error: put.status === 403 || put.status === 404 ? "Token belum punya izin Contents (write) di repo ini" : "GitHub menolak: " + put.status }, 502);
    }
    return json({ error: "Gagal menyimpan, coba lagi" }, 409);
  } catch (e) { return json({ error: "Kesalahan server: " + String(e.message || e) }, 500); }
}
