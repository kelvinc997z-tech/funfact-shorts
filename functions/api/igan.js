// Analitik Instagram lengkap @drack.news (hanya baca): akun 7/28 hari, jangkauan harian, dan 25 postingan terbaru.
// Setiap metrik diminta terpisah; yang ditolak Instagram menjadi null (tidak menggagalkan yang lain).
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
const num = row => { if (!row) return null; const v = row.total_value ? row.total_value.value : row.values && row.values[0] && row.values[0].value; return typeof v === "number" ? v : null; };
async function total(env, metric, since, until) {
  try { return num(((await g(env, IG + "/insights", { metric, period: "day", metric_type: "total_value", since, until })).data || [])[0]); } catch { return null; }
}
async function series(env, metric, since, until) {
  try {
    const r = ((await g(env, IG + "/insights", { metric, period: "day", since, until })).data || [])[0];
    return r && r.values ? r.values.map(v => ({ d: v.end_time.slice(0, 10), v: v.value })) : [];
  } catch { return []; }
}
async function mi(env, id, metric) {
  try { return num(((await g(env, id + "/insights", { metric })).data || [])[0]); } catch { return null; }
}

export async function onRequestPost({ env }) {
  try {
    if (!env.INSTAGRAM_ACCESS_TOKEN) return json({ error: "Token Instagram belum diatur di Cloudflare" }, 501);
    const now = Math.floor(Date.now() / 1000), day = 86400;
    const acc = await g(env, IG, { fields: "username,followers_count,follows_count,media_count" });
    const M = ["reach", "views", "profile_views", "accounts_engaged", "total_interactions", "likes", "comments", "shares", "saves", "follows_and_unfollows"];
    const ranges = {};
    await Promise.all([7, 28].map(async n => {
      const vals = await Promise.all(M.map(m => total(env, m, now - n * day, now)));
      ranges[n] = Object.fromEntries(M.map((m, i) => [m, vals[i]]));
    }));
    const [reachDaily, follDaily] = await Promise.all([series(env, "reach", now - 28 * day, now), series(env, "follower_count", now - 28 * day, now)]);
    const media = (await g(env, IG + "/media", { fields: "id,permalink,timestamp,like_count,comments_count,caption,media_product_type,media_type,thumbnail_url", limit: "25" })).data || [];
    const MM = ["views", "reach", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"];
    const posts = await Promise.all(media.map(async m => {
      const v = await Promise.all(MM.map(k => mi(env, m.id, k)));
      const o = Object.fromEntries(MM.map((k, i) => [k, v[i]]));
      return { id: m.id, url: m.permalink, at: m.timestamp, type: m.media_product_type, cap: (m.caption || "").split("\n")[0].slice(0, 90), thumb: m.thumbnail_url || "",
        likes: m.like_count, comments: m.comments_count, views: o.views, reach: o.reach, saved: o.saved, shares: o.shares, inter: o.total_interactions, avgWatch: o.ig_reels_avg_watch_time, totWatch: o.ig_reels_video_view_total_time };
    }));
    return json({ at: new Date().toISOString(), user: acc.username, followers: acc.followers_count, following: acc.follows_count, posts: acc.media_count, ranges, reachDaily, follDaily, media: posts });
  } catch (e) { return json({ error: String(e.message || e) }, 502); }
}
