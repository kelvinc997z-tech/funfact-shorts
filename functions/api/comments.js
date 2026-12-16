// Komentar terbaru penonton (hanya baca). Login dijaga functions/_middleware.js.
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
  if (!r.ok) {
    let why = ""; try { why = (await r.json()).error.errors[0].reason; } catch {}
    const e = new Error("youtube " + r.status + (why ? " " + why : "")); e.status = r.status; e.why = why; throw e;
  }
  return r.json();
}

export async function onRequestGet({ env }) {
  try {
    if (!env.YT_CLIENT_ID || !env.YT_CLIENT_SECRET) return json({ error: "Kunci YouTube belum diatur di Cloudflare" }, 501);
    const out = { at: new Date().toISOString(), comments: [], errors: {} };
    for (const [k, rtn] of [["kokoh", "YT_REFRESH_TOKEN_KOKOH"], ["drack", "YT_REFRESH_TOKEN_DRACK"]]) {
      if (!env[rtn]) { out.errors[k] = "token belum diatur"; continue; }
      try {
        const tok = await token(env, env[rtn]);
        const up = (await yt(tok, "channels?part=contentDetails&mine=true")).items[0].contentDetails.relatedPlaylists.uploads;
        const pl = (await yt(tok, "playlistItems?part=snippet,contentDetails&maxResults=12&playlistId=" + up)).items;
        for (const it of pl) {
          const vid = it.contentDetails.videoId, vt = it.snippet.title;
          try {
            const r = await yt(tok, "commentThreads?part=snippet&maxResults=20&order=time&textFormat=plainText&videoId=" + vid);
            for (const t of r.items || []) {
              const c = t.snippet.topLevelComment.snippet;
              out.comments.push({ ch: k, vid, vt, a: c.authorDisplayName, txt: c.textDisplay, at: c.publishedAt, lk: c.likeCount || 0, rp: t.snippet.totalReplyCount || 0, own: !!(c.authorChannelId && c.authorChannelId.value === it.snippet.channelId) });
            }
          } catch (e) {
            if (e.why === "insufficientPermissions" || e.status === 401) { out.errors[k] = "token tidak punya izin membaca komentar"; break; }
            if (e.why === "quotaExceeded") { out.errors[k] = "kuota YouTube habis, coba lagi setelah 15:00 WIB"; break; }
            // komentar dimatikan atau video privat: lewati
          }
        }
      } catch (e) { out.errors[k] = String(e.message || e); }
    }
    out.comments.sort((a, b) => b.at.localeCompare(a.at));
    out.comments = out.comments.slice(0, 120);
    return json(out);
  } catch (e) { return json({ error: "Kesalahan server: " + (e && e.message || e) }, 502); }
}
