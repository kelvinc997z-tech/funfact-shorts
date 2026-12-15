// Buat thumbnail Short 1080x1920 dari content JSON: node scripts/thumbnail.js content/<id>.json out/<id>.jpg
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const c = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const th = c.thumbnail || {};
  const top = th.top || c.hook; const big = th.big || c.hook; const emoji = th.emoji || c.segments[0].emoji;
  const T = c.theme;
  if (c.mood === 'calm') {  // kisah/sains: gambar shot sebagai latar, teks emas tenang (tanpa efek glitch horor)
    const imgF = (c.thumbnail && c.thumbnail.image) || `public/${c.id}/img_0_0.jpg`;
    const bg = fs.existsSync(imgF) ? `url(data:image/jpeg;base64,${fs.readFileSync(imgF).toString('base64')})` : T.bg2;
    const html = `<html><body style="margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,'Noto Color Emoji';background:#000">
    <div style="position:absolute;inset:0;background:${bg} center/cover"></div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,transparent 30%,transparent 50%,rgba(0,0,0,.85) 100%)"></div>
    <div style="position:absolute;top:210px;left:60px;right:60px;text-align:center;color:${T.hl};font-size:56px;font-weight:800;letter-spacing:8px;text-shadow:0 4px 18px #000">${top}</div>
    <div style="position:absolute;top:1230px;left:50px;right:50px;text-align:center;color:#fff8e7;font-size:${Math.min(140, Math.floor(2500 / big.length))}px;line-height:1.05;font-weight:900;text-transform:uppercase;
      text-shadow:0 0 40px ${T.hl}99,0 8px 24px #000">${big}</div>
    </body></html>`;
    const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
    await p.setContent(html); await p.waitForTimeout(300);
    await p.screenshot({path: process.argv[3], type: 'jpeg', quality: 88}); await b.close(); return;
  }
  const html = `<html><body style="margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,'Noto Color Emoji';background:#000">
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 48%, ${T.bg2} 0%, ${T.bg1} 50%, #000 85%)"></div>
  <svg style="position:absolute;inset:0" width="1080" height="1920"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".8"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .12 0"/></filter><rect width="1080" height="1920" filter="url(#g)"/></svg>
  <div style="position:absolute;top:200px;left:60px;right:60px;text-align:center;color:${T.hl};font-size:64px;font-weight:900;letter-spacing:4px;text-shadow:0 4px 0 #000">${top}</div>
  <div style="position:absolute;top:560px;left:0;right:0;text-align:center;font-size:520px;filter:grayscale(.4) contrast(1.2) drop-shadow(0 0 60px ${T.hl}) drop-shadow(0 40px 40px #000)">${emoji}</div>
  <div style="position:absolute;top:1180px;left:50px;right:50px;text-align:center;color:#fff;font-size:${Math.min(150, Math.floor(2600 / big.length))}px;line-height:1.02;font-weight:900;text-transform:uppercase;
    -webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:-6px 0 0 rgba(255,0,40,.8),6px 0 0 rgba(0,220,255,.6),0 12px 0 #000">${big}</div>
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.75) 100%)"></div>
  </body></html>`;
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  await p.setContent(html); await p.waitForTimeout(300);
  await p.screenshot({path: process.argv[3], type: 'jpeg', quality: 88}); await b.close();
})();
