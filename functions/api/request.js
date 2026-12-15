// Menyimpan permintaan dari dasbor sebagai berkas requests/<waktu>.json di repo.
// Login dijaga functions/_middleware.js. Butuh GITHUB_TOKEN (Contents: write).
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });

export async function onRequestPost({ request, env }) {
  try {
    let b; try { b = await request.json(); } catch { return json({ error: "Body tidak valid" }, 400); }
    const text = String(b.text || "").trim();
    if (!text || text.length > 2000) return json({ error: "Tulis permintaan (maksimal 2000 karakter)" }, 400);
    if (!env.GITHUB_TOKEN) return json({ error: "GITHUB_TOKEN belum diatur" }, 500);
    const repo = env.GITHUB_REPO || "kelvinc997z-tech/funfact-shorts", br = env.GITHUB_BRANCH || "main";
    const at = new Date().toISOString(), name = at.replace(/[:.]/g, "-");
    const body = JSON.stringify({ at, source: "dasbor", text }, null, 2) + "\n";
    const bytes = new TextEncoder().encode(body); let bin = "";
    for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
    const r = await fetch(`https://api.github.com/repos/${repo}/contents/requests/${name}.json`, {
      method: "PUT",
      headers: { authorization: "Bearer " + env.GITHUB_TOKEN, "user-agent": "dash", accept: "application/vnd.github+json" },
      body: JSON.stringify({ message: "Permintaan dari dasbor", content: btoa(bin), branch: br }),
    });
    if (!r.ok) return json({ error: "GitHub menolak: " + r.status }, 502);
    return json({ ok: true });
  } catch (e) { return json({ error: "Kesalahan server: " + (e && e.message || e) }, 500); }
}
