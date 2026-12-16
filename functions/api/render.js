// Render dan posting dari dasbor lewat GitHub Actions (workflow_dispatch). Login dijaga functions/_middleware.js.
// Env: GITHUB_TOKEN (fine-grained; Contents: write, Actions: read dan write, repo funfact-shorts).
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const repoOf = env => env.GITHUB_REPO || "kelvinc997z-tech/funfact-shorts";
const hdr = env => ({ authorization: "Bearer " + env.GITHUB_TOKEN, "user-agent": "dash", accept: "application/vnd.github+json" });
const gh = (env, p, o = {}) => fetch(`https://api.github.com/repos/${repoOf(env)}/${p}`, { ...o, headers: { ...hdr(env), ...(o.headers || {}) } });
const WF = { drack: "drack-upload.yml", kokoh: "daily-upload.yml" };
const IGREPO = "kelvinc997z-tech/Drack-News";
const ghIg = (env, p, o = {}) => fetch(`https://api.github.com/repos/${IGREPO}/${p}`, { ...o, headers: { ...hdr(env), ...(o.headers || {}) } });
const IGPOST = { news: { phase: "morning", recover_morning: "true" }, faq: { phase: "faq", recover_faq: "true" }, extra: { phase: "extra" }, "extra-followup": { phase: "extra-followup" } };
const wibDate = () => new Date(Date.now() + 7 * 36e5).toISOString().slice(0, 10);

async function igAction(env, b) {
  const act = String(b.action || ""), key = String(b.key || ""), story = String(b.story || "");
  if (!["render", "post", "post_ready"].includes(act)) return json({ error: "Input tidak valid" }, 400);
  if (act === "render") {
    if (!/^[a-z0-9][a-z0-9-]{1,90}$/.test(story)) return json({ error: "Nama episode tidak valid" }, 400);
    const ref = await ghIg(env, `git/ref/heads/production/${story}`);
    if (ref.status !== 200) return json({ error: "Cabang produksi episode ini tidak ditemukan" }, 404);
    const d = await ghIg(env, "actions/workflows/drack-render.yml/dispatches", { method: "POST", body: JSON.stringify({ ref: "production/" + story, inputs: { episode: story, mode: "cached" } }) });
    if (d.status === 403 || d.status === 404) return json({ error: "Token belum punya izin Actions (Read dan write) di repo Drack-News" }, 403);
    if (d.status !== 204) return json({ error: "GitHub menolak: " + d.status }, 502);
    return json({ ok: true, ig: true, action: act });
  }
  const m = /^(\d{4}-\d{2}-\d{2}):(news|faq|extra|extra-followup)$/.exec(key);
  if (!m) return json({ error: "Kunci antrean tidak valid" }, 400);
  if (m[1] !== wibDate()) return json({ error: "Hanya naskah berjadwal hari ini yang bisa diposting dari dasbor" }, 409);
  const mf = await ghIg(env, `contents/growth/queue/${m[1]}-${m[2]}.json`);
  if (mf.status !== 200) return json({ error: "Manifest antrean hari ini tidak ditemukan" }, 404);
  const st = await ghIg(env, "contents/state.json?ref=drack-v2-state");
  if (st.status === 200) {
    const j = await st.json();
    try {
      const state = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(j.content.replace(/\n/g, "")), c => c.charCodeAt(0))));
      const p = (state.posts || {})[key];
      if (p && ["published", "pending"].includes(p.status)) return json({ error: "Slot ini sudah " + (p.status === "published" ? "tayang" : "dalam proses publikasi (pending)") }, 409);
    } catch {}
  }
  const d = await ghIg(env, "actions/workflows/drack-master.yml/dispatches", { method: "POST", body: JSON.stringify({ ref: "main", inputs: IGPOST[m[2]] }) });
  if (d.status === 403 || d.status === 404) return json({ error: "Token belum punya izin Actions (Read dan write) di repo Drack-News" }, 403);
  if (d.status !== 204) return json({ error: "GitHub menolak: " + d.status }, 502);
  return json({ ok: true, ig: true, action: act, key });
}

export async function onRequestGet({ env }) {
  try {
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 501);
    const a = await gh(env, "actions/artifacts?per_page=100");
    if (a.status === 403 || a.status === 404) return json({ error: "Token belum punya izin Actions (Read) di repo ini" }, 403);
    if (!a.ok) return json({ error: "GitHub " + a.status }, 502);
    const arts = {};
    for (const x of (await a.json()).artifacts || []) if (!x.expired && !arts[x.name]) arts[x.name] = { at: x.created_at, exp: x.expires_at };
    const running = [];
    for (const [k, f] of Object.entries(WF)) for (const st of ["in_progress", "queued"]) {
      const r = await gh(env, `actions/workflows/${f}/runs?status=${st}&per_page=5`);
      if (r.ok) for (const x of (await r.json()).workflow_runs || []) running.push({ ch: k, status: st, at: x.created_at, url: x.html_url });
    }
    for (const f of ["drack-render.yml", "drack-master.yml"]) for (const st of ["in_progress", "queued"]) {
      const r = await ghIg(env, `actions/workflows/${f}/runs?status=${st}&per_page=5`);
      if (r.ok) for (const x of (await r.json()).workflow_runs || []) running.push({ ch: "ig", status: st, at: x.created_at, url: x.html_url });
    }
    const last = {};
    {
      const rs = [];
      for (const f of ["drack-render.yml", "drack-master.yml"]) {
        const r = await ghIg(env, `actions/workflows/${f}/runs?status=completed&per_page=1`);
        const x = r.ok ? ((await r.json()).workflow_runs || [])[0] : null;
        if (x) rs.push({ conclusion: x.conclusion, at: x.updated_at, url: x.html_url });
      }
      rs.sort((a, b) => new Date(b.at) - new Date(a.at)); if (rs[0]) last.ig = rs[0];
    }
    for (const [k, f] of Object.entries(WF)) {
      const r = await gh(env, `actions/workflows/${f}/runs?status=completed&per_page=1`);
      const x = r.ok ? ((await r.json()).workflow_runs || [])[0] : null;
      if (x) last[k] = { conclusion: x.conclusion, at: x.updated_at, url: x.html_url };
    }
    return json({ at: new Date().toISOString(), artifacts: arts, running, last });
  } catch (e) { return json({ error: String(e.message || e) }, 502); }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 501);
    let b; try { b = await request.json(); } catch { return json({ error: "Body tidak valid" }, 400); }
    if (b.channel === "ig") return await igAction(env, b);
    const id = String(b.id || ""), act = String(b.action || "");
    const isDrack = /^drack-[a-z0-9-]+$/.test(id), isKokoh = /^\d{4}-\d{2}-\d{2}-[a-z0-9-]+$/.test(id);
    if ((!isDrack && !isKokoh) || !["render", "post", "post_ready", "post_now"].includes(act)) return json({ error: "Input tidak valid" }, 400);
    const ch = isDrack ? "drack" : "kokoh";
    const dir = isDrack ? "content-drack" : "content", upDir = isDrack ? "uploaded-drack" : "uploaded";
    const f = await gh(env, `contents/${dir}/${id}.json`);
    if (f.status !== 200) return json({ error: "Naskah tidak ditemukan" }, 404);
    if (act === "post" || act === "post_ready" || act === "post_now") {
      if ((await gh(env, `contents/${upDir}/${id}.txt`)).status === 200) return json({ error: "Naskah ini sudah diunggah" }, 409);
      if (isDrack) {
        const j = await f.json();
        const txt = new TextDecoder().decode(Uint8Array.from(atob(j.content.replace(/\n/g, "")), c => c.charCodeAt(0)));
        if (!/"approved":\s*true/.test(txt)) return json({ error: "Naskah Drack belum disetujui" }, 409);
      }
    }
    if (act === "post_ready" || act === "post_now") {
      const ar = await gh(env, `actions/artifacts?name=${id}&per_page=20`);
      const has = ar.ok && ((await ar.json()).artifacts || []).some(x => !x.expired);
      if (!has) return json({ error: "Berkas render tidak ada atau sudah kedaluwarsa. Render ulang dulu." }, 409);
    }
    const inputs = { id, upload: act === "render" ? "false" : "true" };
    if (act === "post_ready" || act === "post_now") inputs.post_only = "true";
    if (act === "post_now") inputs.publish_now = "true";
    if (act === "post" || act === "post_ready") {  // tanggal dan jam tayang pilihan (WIB)
      const dt = String(b.date || ""), tm = String(b.time || "");
      if (dt) {
        const today = wibDate(), max = new Date(Date.now() + 7 * 36e5 + 90 * 864e5).toISOString().slice(0, 10);
        if (!/^\d{4}-\d{2}-\d{2}$/.test(dt) || dt < today || dt > max) return json({ error: "Tanggal tayang tidak valid (hari ini sampai 90 hari ke depan)" }, 400);
        inputs.publish_date = dt;
      }
      if (tm) {
        if (!/^(06:30|12:00|17:40|21:00)$/.test(tm)) return json({ error: "Jam tayang tidak valid" }, 400);
        inputs.publish_time = tm;
      }
    }
    const d = await gh(env, `actions/workflows/${WF[ch]}/dispatches`, { method: "POST", body: JSON.stringify({ ref: "main", inputs }) });
    if (d.status === 403 || d.status === 404) return json({ error: "Token belum punya izin Actions (Read dan write) di repo ini" }, 403);
    if (d.status !== 204) return json({ error: "GitHub menolak: " + d.status }, 502);
    return json({ ok: true, id, action: act });
  } catch (e) { return json({ error: "Kesalahan server: " + String(e.message || e) }, 500); }
}
