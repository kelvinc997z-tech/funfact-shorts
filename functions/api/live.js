// Angka hampir real-time dari YouTube Data API. Login dijaga functions/_middleware.js.
// Env (secret Cloudflare): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN_KOKOH, YT_REFRESH_TOKEN_DRACK.
const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", "cache-control": "no-store" } });

async function token(env, rt) {
  const r = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ client_id: env.YT_CLIENT_ID, client_secret: env.YT_CLIENT_SECRET, refresh_token: rt, grant_type: "refresh_token" }),
  });
  if (!r.ok) throw new Error("token " + r.status);
  return (await r.json()).access_token;
}
async function yt(tok, path) {
  const r = await fetch("https://www.googleapis.com/youtube/v3/" + path, { headers: { authorization: "Bearer " + tok } });
  if (!r.ok) throw new Error("youtube " + r.status);
  return r.json();
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.YT_CLIENT_ID || !env.YT_CLIENT_SECRET) return json({ error: "Kunci YouTube belum diatur di Cloudflare" }, 501);
    let b; try { b = await request.json(); } catch { b = {}; }
    const out = { at: new Date().toISOString(), vids: {} };
    for (const [k, rtn] of [["kokoh", "YT_REFRESH_TOKEN_KOKOH"], ["drack", "YT_REFRESH_TOKEN_DRACK"]]) {
      if (!env[rtn]) continue;
      const tok = await token(env, env[rtn]);
      const ch = (await yt(tok, "channels?part=statistics&mine=true")).items[0].statistics;
      out[k] = { subs: +ch.subscriberCount, views: +ch.viewCount, videos: +ch.videoCount };
      // 15 unggahan terbaru channel, supaya video baru langsung terbaca tanpa menunggu sinkron tiap jam
      try {
        const up = (await yt(tok, "channels?part=contentDetails&mine=true")).items[0].contentDetails.relatedPlaylists.uploads;
        const pl = (await yt(tok, "playlistItems?part=contentDetails&maxResults=15&playlistId=" + up)).items.map(i => i.contentDetails.videoId);
        const rv = (await yt(tok, "videos?part=snippet,status,statistics&id=" + pl.join(","))).items;
        (out.recent = out.recent || {})[k] = rv.map(v => ({ id: v.id, title: v.snippet.title, p: v.status.privacyStatus, at: v.status.publishAt || v.snippet.publishedAt, v: +(v.statistics.viewCount || 0), l: +(v.statistics.likeCount || 0), c: +(v.statistics.commentCount || 0) }));
      } catch {}
      const ids = (Array.isArray(b[k]) ? b[k] : []).filter(i => /^[\w-]{11}$/.test(i)).slice(0, 50);
      if (ids.length) {
        const vs = await yt(tok, "videos?part=statistics&id=" + ids.join(","));
        for (const v of vs.items) out.vids[v.id] = { v: +(v.statistics.viewCount || 0), l: +(v.statistics.likeCount || 0), c: +(v.statistics.commentCount || 0) };
      }
    }
    return json(out);
  } catch (e) { return json({ error: "Kesalahan server: " + (e && e.message || e) }, 502); }
}
