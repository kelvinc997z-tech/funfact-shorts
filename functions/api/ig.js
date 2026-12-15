// Statistik Instagram @drack.news (hanya baca). Login dijaga functions/_middleware.js.
// Env (secret Cloudflare): INSTAGRAM_ACCESS_TOKEN. ID akun bukan rahasia.
const IG = "17841472332364409", G = "https://graph.facebook.com/v23.0";
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });

async function g(env, path, q = {}) {
  const u = new URL(G + "/" + path);
  Object.entries(q).forEach(([k, v]) => u.searchParams.set(k, v));
  const r = await fetch(u, { headers: { authorization: "Bearer " + env.INSTAGRAM_ACCESS_TOKEN } });
  if (!r.ok) {
    let code = ""; try { const e = (await r.json()).error || {}; code = e.code ? " kode " + e.code : ""; } catch {}
    throw new Error("Instagram HTTP " + r.status + code);
  }
  return r.json();
}
async function insight(env, id, metric) {
  try {
    const rows = (await g(env, id + "/insights", { metric })).data || [];
    const row = rows[0]; if (!row) return null;
    const v = row.values && row.values[0] ? row.values[0].value : row.total_value && row.total_value.value;
    return typeof v === "number" ? v : null;
  } catch { return null; }
}

export async function onRequestPost({ env }) {
  try {
    if (!env.INSTAGRAM_ACCESS_TOKEN) return json({ error: "Token Instagram belum diatur di Cloudflare" }, 501);
    const acc = await g(env, IG, { fields: "username,followers_count,follows_count,media_count" });
    const media = (await g(env, IG + "/media", { fields: "id,permalink,timestamp,like_count,comments_count,caption,media_product_type,thumbnail_url", limit: "12" })).data || [];
    const rows = await Promise.all(media.map(async m => {
      const [views, reach, saved, shares] = await Promise.all(["views", "reach", "saved", "shares"].map(k => insight(env, m.id, k)));
      return { id: m.id, url: m.permalink, at: m.timestamp, likes: m.like_count, comments: m.comments_count, type: m.media_product_type,
        thumb: m.thumbnail_url || "", cap: (m.caption || "").split("\n")[0].slice(0, 90), views, reach, saved, shares };
    }));
    return json({ at: new Date().toISOString(), user: acc.username, followers: acc.followers_count, following: acc.follows_count, posts: acc.media_count, media: rows });
  } catch (e) {
    return json({ error: String(e.message || e) }, 502);
  }
}
