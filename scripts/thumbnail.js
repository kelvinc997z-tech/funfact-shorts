// Thumbnail Short 1080x1920 dari content JSON: node scripts/thumbnail.js content/<id>.json out/<id>.jpg
// Desain: gambar adegan sebagai latar penuh, judul besar di pita tengah (aman untuk potongan 16:9 di
// hasil pencarian dan halaman channel), kata kunci berwarna, lencana kategori, dan strip merek di bawah.
const {chromium} = require('playwright');
const fs = require('fs');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const LOGO = `<svg width="64" height="64" viewBox="0 0 64 64"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c4b8ff"/><stop offset="1" stop-color="#8a76ee"/></linearGradient></defs><rect width="64" height="64" rx="18" fill="url(#lg)"/><path fill="#fff" fill-rule="evenodd" d="M18 14h15c10 0 16 7 16 18s-6 18-16 18H18V14zm9 8v20h5c5 0 8-4 8-10s-3-10-8-10h-5z"/><circle cx="50" cy="50" r="7.5" fill="#f28b5b"/></svg>`;

// siluet hitam tanpa wajah untuk kisah nabi (permintaan pemilik channel; tidak ada wajah atau detail)
const SIL = `<svg width="300" height="470" viewBox="0 0 200 314" style="filter:drop-shadow(0 0 22px rgba(243,201,105,.8)) drop-shadow(0 0 70px rgba(243,201,105,.4))">
<g fill="#000"><path d="M100 8c20 0 32 14 32 32 0 10-4 17-9 22 14 4 26 14 30 30 9 38 12 88 20 150l6 72H21l6-72c8-62 11-112 20-150 4-16 16-26 30-30-5-5-9-12-9-22 0-18 12-32 32-32z"/><rect x="168" y="24" width="8" height="290" rx="4"/><path d="M172 30c-12-3-16 8-7 11l7-4z"/></g></svg>`;
// pecah judul jadi baris (maks 3), kata ber-angka atau tanda tanya diberi warna sorot
function lines(big) {
  const w = big.split(/\s+/).filter(Boolean); let best = null;
  const rec = (i, cur, k) => {
    if (i === w.length) { if (cur.length === k && !(w.length > 2 && cur.some(l => l.join(' ').length <= 2))) { const mx = Math.max(...cur.map(l => l.join(' ').length)), f = Math.min(1000 / (mx * 0.62), 560 / k, 200); if (!best || f > best.f + 1) best = {f, L: cur.map(l => l.slice())}; } return; }
    if (cur.length < k) rec(i + 1, [...cur, [w[i]]], k);
    if (cur.length) { const c2 = cur.map(l => l.slice()); c2[c2.length - 1].push(w[i]); rec(i + 1, c2, k); }
  };
  for (let k = 1; k <= Math.min(3, w.length); k++) rec(0, [], k);
  return best.L;
}
const hot = x => /\d|[?!]|^[A-Z]{6,}$/.test(x);

(async () => {
  const c = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const th = c.thumbnail || {};
  const top = th.top || c.hook, big = (th.big || c.hook || '').toUpperCase();
  const T = c.theme, calm = c.mood === 'calm', drack = c.channel === 'drack' || /^drack-/.test(c.id || '');
  const imgF = th.image || `public/${c.id}/img_0_0.jpg`;
  const hasImg = fs.existsSync(imgF);
  const bg = hasImg ? `url(data:image/jpeg;base64,${fs.readFileSync(imgF).toString('base64')})` : `radial-gradient(ellipse at 50% 45%, ${T.bg2} 0%, ${T.bg1} 60%, #000 100%)`;
  const L = lines(big), n = L.length, longest = Math.max(...L.map(l => l.join(' ').length));
  const fs1 = Math.floor(Math.min(200, 1000 / (longest * 0.62), 560 / n));
  const hotC = calm ? '#f3c969' : (T.hl && T.hl !== '#ffffff' ? '#ffd23f' : '#ffd23f');
  const head = L.map(l => `<div>${l.map(x => `<span style="color:${hot(x) && !calm ? hotC : (calm && x === L[n - 1][L[n - 1].length - 1] ? hotC : '#fff')}">${esc(x)}</span>`).join(' ')}</div>`).join('');
  const chipBg = calm ? 'rgba(20,14,6,.62)' : 'rgba(8,8,10,.66)', chipBd = calm ? '#f3c969' : '#ff3b4d';
  const prophet = drack && /nabi|adam|ashabul/i.test((c.id || '') + ' ' + (c.series || '')) && !/thaharah/i.test(c.id || '');
  const brand = drack ? 'DRACK BERCERITA' : 'KOKOH KLEPON';
  const html = `<html><body style="margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,'Noto Color Emoji',sans-serif;background:#000">
  <div style="position:absolute;inset:0;background:${bg} center/cover;filter:${calm ? 'saturate(1.05) contrast(1.08) brightness(.92)' : 'saturate(1) contrast(1.15) brightness(1.0)'}"></div>
  ${hasImg ? '' : `<div style="position:absolute;top:520px;left:0;right:0;text-align:center;font-size:460px;filter:drop-shadow(0 0 60px ${T.hl}) drop-shadow(0 30px 30px #000)">${esc(th.emoji || (c.segments && c.segments[0].emoji) || '')}</div>`}
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.6) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 50%,rgba(0,0,0,.78) 100%)"></div>
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 50%,rgba(0,0,0,.55) 100%)"></div>
  ${prophet ? `<div style="position:absolute;left:0;right:0;top:1190px;height:560px;background:radial-gradient(ellipse at 50% 70%,rgba(243,201,105,.55) 0%,rgba(243,201,105,0) 62%)"></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:330px;background:linear-gradient(0deg,#000 0%,#000 38%,rgba(0,0,0,0) 100%)"></div>
  <div style="position:absolute;left:390px;top:1290px">${SIL}</div>` : ''}
  ${calm ? '' : `<div style="position:absolute;inset:0;background:${T.bg2};mix-blend-mode:soft-light;opacity:.55"></div>`}
  <div style="position:absolute;top:150px;left:60px;display:flex;align-items:center;gap:18px;padding:18px 32px 18px 26px;border-radius:60px;background:${chipBg};border:3px solid ${chipBd};box-shadow:0 8px 30px #0008">
    <span style="width:22px;height:22px;border-radius:50%;background:${chipBd};box-shadow:0 0 18px ${chipBd}"></span>
    <span style="color:#fff;font-size:44px;font-weight:800;letter-spacing:4px">${esc(top)}</span></div>
  <div style="position:absolute;top:660px;left:50px;right:50px;height:600px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
    font-size:${fs1}px;line-height:1.0;font-weight:900;letter-spacing:-2px;-webkit-text-stroke:${Math.round(fs1 / 18)}px #000;paint-order:stroke fill;
    text-shadow:0 10px 0 #000,0 0 50px rgba(0,0,0,.85)${calm ? `,0 0 60px ${T.hl}55` : ''}">${head}</div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:210px;background:linear-gradient(0deg,rgba(0,0,0,.92),transparent)"></div>
  <div style="position:absolute;left:60px;right:60px;bottom:90px;display:flex;align-items:center;gap:22px;color:#fff">
    ${LOGO}<div style="font-size:42px;font-weight:800;letter-spacing:5px">${brand}</div>
    <div style="flex:1;height:4px;background:${calm ? '#f3c969' : '#ff3b4d'};border-radius:2px;opacity:.8"></div>
    <div style="font-size:34px;font-weight:700;letter-spacing:3px;opacity:.85">${drack ? 'KISAH & ILMU' : 'FAKTA SERAM'}</div></div>
  </body></html>`;
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  await p.setContent(html); await p.waitForTimeout(400);
  await p.screenshot({path: process.argv[3], type: 'jpeg', quality: 90}); await b.close();
})();
