// Cloudflare Pages Function: Setujui/Tolak naskah Drack -> ubah content-drack/<id>.json (atau content-long/ untuk video regular) di GitHub.
// Env (secret/variable di Cloudflare Pages): GITHUB_TOKEN (fine-grained, Contents: write, repo ini saja),
// (login dijaga functions/_middleware.js), GITHUB_REPO (default kelvinc997z-tech/funfact-shorts), GITHUB_BRANCH (default main).
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });

export async function onRequestPost(ctx) {
  try { return await handle(ctx); } catch (e) { return json({ error: "Kesalahan server: " + (e && e.message || e) }, 500); }
}

async function handle({ request, env }) {
  const who = "admin";
  let b; try { b = await request.json(); } catch { return json({ error: "Body tidak valid" }, 400); }
  const id = String(b.id || ""), dec = String(b.decision || "");
  if (!/^drack-[a-z0-9-]+$/.test(id) || !["approve", "deny", "clear"].includes(dec)) return json({ error: "Input tidak valid" }, 400);
  if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 500);
  const repo = env.GITHUB_REPO || "kelvinc997z-tech/funfact-shorts", br = env.GITHUB_BRANCH || "main";
  const H = { authorization: "Bearer " + env.GITHUB_TOKEN, "user-agent": "dash", accept: "application/vnd.github+json" };
  const api = (p, o = {}) => fetch(`https://api.github.com/repos/${repo}/contents/${p}`, { ...o, headers: { ...H, ...(o.headers || {}) } });

  const up = await api(`uploaded-drack/${id}.txt?ref=${br}`);
  if (up.status === 200) return json({ error: "Naskah ini sudah diunggah, tidak bisa diubah" }, 409);

  const path = `${id.startsWith("drack-long-") ? "content-long" : "content-drack"}/${id}.json`;
  const r = await api(`${path}?ref=${br}`);
  if (r.status !== 200) return json({ error: "Naskah tidak ditemukan" }, 404);
  const f = await r.json();
  let txt = new TextDecoder().decode(Uint8Array.from(atob(f.content.replace(/\n/g, "")), c => c.charCodeAt(0)));
  const approved = dec === "approve";
  if (!/"approved":\s*(true|false)/.test(txt)) return json({ error: "Field approved tidak ada di file" }, 500);
  txt = txt.replace(/"approved":\s*(true|false)/, `"approved": ${approved}`);
  txt = txt.replace(/\n\s*"rejected":\s*(true|false),?/, "");
  if (dec === "deny") txt = txt.replace(/"approved": false/, '"approved": false,\n  "rejected": true');
  const bytes = new TextEncoder().encode(txt); let bin = "";
  for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
  const enc = btoa(bin);
  const msg = { approve: "Setujui", deny: "Tolak", clear: "Batalkan keputusan" }[dec] + ` ${id} dari dasbor (${who})`;
  const put = await api(path, { method: "PUT", body: JSON.stringify({ message: msg, content: enc, sha: f.sha, branch: br }) });
  if (!put.ok) return json({ error: "GitHub menolak: " + put.status }, 502);
  return json({ ok: true, id, decision: dec });
}
