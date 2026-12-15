// Notifikasi: run GitHub Actions terbaru dari repo konten dan repo Drack News. Hanya baca.
// Env: GITHUB_TOKEN (Actions: read pada kedua repo). Login dijaga functions/_middleware.js.
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });
const SRC = [
  { repo: "kelvinc997z-tech/funfact-shorts", wf: "drack-upload.yml", label: "Drack Bercerita" },
  { repo: "kelvinc997z-tech/funfact-shorts", wf: "daily-upload.yml", label: "Kokoh Klepon" },
  { repo: "kelvinc997z-tech/Drack-News", wf: "drack-master.yml", label: "Drack News (IG) posting" },
  { repo: "kelvinc997z-tech/Drack-News", wf: "drack-render.yml", label: "Drack News (IG) render" },
];

export async function onRequestGet({ env }) {
  try {
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur di Cloudflare" }, 501);
    const H = { authorization: "Bearer " + env.GITHUB_TOKEN, "user-agent": "dash", accept: "application/vnd.github+json" };
    const runs = [], errors = [];
    await Promise.all(SRC.map(async s => {
      const r = await fetch(`https://api.github.com/repos/${s.repo}/actions/workflows/${s.wf}/runs?per_page=8`, { headers: H });
      if (!r.ok) { errors.push(s.label + ": HTTP " + r.status); return; }
      for (const x of (await r.json()).workflow_runs || [])
        runs.push({ src: s.label, status: x.status, conclusion: x.conclusion, event: x.event, at: x.created_at, end: x.updated_at, url: x.html_url });
    }));
    runs.sort((a, b) => new Date(b.at) - new Date(a.at));
    return json({ at: new Date().toISOString(), runs: runs.slice(0, 40), errors });
  } catch (e) { return json({ error: String(e.message || e) }, 502); }
}
