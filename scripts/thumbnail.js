// Thumbnail Short 1080x1920 dari content JSON: node scripts/thumbnail.js content/<id>.json out/<id>.jpg
// Desain: gambar adegan sebagai latar penuh, judul besar di pita tengah (aman untuk potongan 16:9 di
// hasil pencarian dan halaman channel), lencana kategori, dan strip merek di bawah.
// Kokoh: kata kunci berwarna. Drack: permintaan pemilik 24 Des 2026, satu warna dan tanpa hiasan (lihat drackHtml).
const {chromium} = require('playwright');
const fs = require('fs');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const LOGO = `<svg width="64" height="64" viewBox="0 0 64 64"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c4b8ff"/><stop offset="1" stop-color="#8a76ee"/></linearGradient></defs><rect width="64" height="64" rx="18" fill="url(#lg)"/><path fill="#fff" fill-rule="evenodd" d="M18 14h15c10 0 16 7 16 18s-6 18-16 18H18V14zm9 8v20h5c5 0 8-4 8-10s-3-10-8-10h-5z"/><circle cx="50" cy="50" r="7.5" fill="#f28b5b"/></svg>`;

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
  const brand = drack ? 'DRACK BERCERITA' : 'KOKOH KLEPON';
  // Alasan tiap pilihan (aturan antislop: teknik harus punya tujuan):
  // - judul putih semua: kontras tertinggi di atas foto gelap, dan mata membaca satu kalimat utuh, bukan dua potong
  // - pita gelap di belakang judul menggantikan garis tepi tebal, bayangan keras, dan pendar: satu cara untuk satu tujuan (terbaca)
  // - nama seri berupa teks biasa: tanpa kapsul, garis tepi, dan titik menyala, karena bukan tombol atau status
  // - merek cukup logo dan nama: garis hias dan slogan tidak menambah informasi
  const drackHtml = `<html><body style="margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;background:#000;color:#fff">
  <div style="position:absolute;inset:0;background:${bg} center/cover;filter:contrast(1.05) brightness(.9)"></div>
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.62) 0%,rgba(0,0,0,.18) 20%,rgba(0,0,0,.5) 36%,rgba(0,0,0,.6) 50%,rgba(0,0,0,.5) 64%,rgba(0,0,0,.2) 80%,rgba(0,0,0,.85) 100%)"></div>
  <div style="position:absolute;top:160px;left:64px;right:64px;font-size:46px;font-weight:700;letter-spacing:1px;text-shadow:0 2px 14px rgba(0,0,0,.8)">${esc(top)}</div>
  <div id="judul" style="position:absolute;top:660px;left:50px;right:50px;height:600px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
    font-size:${fs1}px;line-height:1.04;font-weight:900;letter-spacing:-2px;text-shadow:0 4px 26px rgba(0,0,0,.75)">${L.map(l => `<div><span>${esc(l.join(' '))}</span></div>`).join('')}</div>
  <div style="position:absolute;left:64px;bottom:92px;display:flex;align-items:center;gap:22px">${LOGO}<div style="font-size:42px;font-weight:800;letter-spacing:1px">Drack Bercerita</div></div>
  </body></html>`;
  // Video regular 16:9 (format long): rata kiri, pojok kanan bawah dikosongkan karena YouTube menaruh label durasi di sana.
  const long = c.format === 'long';
  const longHtml = `<html><body style="margin:0;width:1280px;height:720px;overflow:hidden;font-family:Inter,'Noto Naskh Arabic',sans-serif;background:#000;color:#fff">
  <div style="position:absolute;inset:0;background:${bg} center/cover;filter:contrast(1.05) brightness(.95)"></div>
  <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.72) 0%,rgba(0,0,0,.5) 45%,rgba(0,0,0,.08) 100%)"></div>
  <div style="position:absolute;top:52px;left:60px;font-size:${th.topUkuran || 34}px;font-weight:700;letter-spacing:1px;text-shadow:0 2px 10px rgba(0,0,0,.8)">${esc(top)}</div>
  <div id="judul" style="position:absolute;top:120px;left:56px;right:56px;height:470px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;
    font-size:${Math.floor(Math.min(190, 1080 / (longest * 0.62), 450 / n))}px;line-height:1.04;font-weight:900;letter-spacing:-2px;text-shadow:0 4px 22px rgba(0,0,0,.75)">${L.map(l => `<div><span>${esc(l.join(' '))}</span></div>`).join('')}</div>
  <div style="position:absolute;left:60px;bottom:44px;display:flex;align-items:center;gap:18px">${drack ? LOGO : ''}<div style="font-size:34px;font-weight:800;letter-spacing:1px">${drack ? 'Drack Bercerita' : 'Kokoh Klepon'}</div></div>
  </body></html>`;
  // Video regular Kokoh: tulisan putih polos di panel warna rata, foto utuh di sebelahnya. Tanpa gradasi dan bayangan (permintaan pemilik 24 Des 2026).
  const panelHtml = `<html><body style="margin:0;width:1280px;height:720px;overflow:hidden;font-family:Inter,sans-serif;background:#04141a;color:#fff">
  <div style="position:absolute;top:0;right:0;bottom:0;width:720px;background:${bg} center/cover"></div>
  <div style="position:absolute;top:0;left:0;bottom:0;width:560px;background:#04141a"></div>
  <div style="position:absolute;top:62px;left:56px;font-size:${th.topUkuran || 44}px;font-weight:800">${esc(top)}</div>
  <div id="judul" style="position:absolute;top:140px;left:52px;width:480px;height:440px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;
    font-size:${Math.floor(Math.min(150, 480 / (longest * 0.62), 430 / n))}px;line-height:1.04;font-weight:900;letter-spacing:-3px">${L.map(l => `<div><span>${esc(l.join(' '))}</span></div>`).join('')}</div>
  <div style="position:absolute;left:52px;bottom:44px;display:flex;align-items:center;gap:20px;font-size:38px;font-weight:700">
    <svg width="124" height="58" viewBox="70 250 660 300" style="overflow:visible"><defs><clipPath id="m"><path d="M90 400 Q400 150 710 400 Q400 650 90 400 Z"/></clipPath></defs><path d="M90 400 Q400 150 710 400 Q400 650 90 400 Z" fill="#f2e6d8"/>
      <g clip-path="url(#m)"><circle cx="480" cy="395" r="144" fill="#7a0d08"/><circle cx="480" cy="395" r="120" fill="#e8341c"/><circle cx="480" cy="395" r="76" fill="#ff8a3a"/><ellipse cx="480" cy="395" rx="38" ry="116"/><circle cx="535" cy="340" r="22" fill="#fff"/></g></svg>Kokoh Klepon</div>
  </body></html>`;
  const html = long && !drack ? panelHtml : long ? longHtml : drack ? drackHtml : `<html><body style="margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,'Noto Color Emoji',sans-serif;background:#000">
  <div style="position:absolute;inset:0;background:${bg} center/cover;filter:${calm ? 'saturate(1.05) contrast(1.08) brightness(.92)' : 'saturate(1) contrast(1.15) brightness(1.0)'}"></div>
  ${hasImg ? '' : `<div style="position:absolute;top:520px;left:0;right:0;text-align:center;font-size:460px;filter:drop-shadow(0 0 60px ${T.hl}) drop-shadow(0 30px 30px #000)">${esc(th.emoji || (c.segments && c.segments[0].emoji) || '')}</div>`}
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.6) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 50%,rgba(0,0,0,.78) 100%)"></div>
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 50%,rgba(0,0,0,.55) 100%)"></div>
  ${calm ? '' : `<div style="position:absolute;inset:0;background:${T.bg2};mix-blend-mode:soft-light;opacity:.55"></div>`}
  <div style="position:absolute;top:150px;left:60px;display:flex;align-items:center;gap:18px;padding:18px 32px 18px 26px;border-radius:60px;background:${chipBg};border:3px solid ${chipBd};box-shadow:0 8px 30px #0008">
    <span style="width:22px;height:22px;border-radius:50%;background:${chipBd};box-shadow:0 0 18px ${chipBd}"></span>
    <span style="color:#fff;font-size:44px;font-weight:800;letter-spacing:4px">${esc(top)}</span></div>
  <div id="judul" style="position:absolute;top:660px;left:50px;right:50px;height:600px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
    font-size:${fs1}px;line-height:1.0;font-weight:900;letter-spacing:-2px;-webkit-text-stroke:${Math.round(fs1 / 18)}px #000;paint-order:stroke fill;
    text-shadow:0 10px 0 #000,0 0 50px rgba(0,0,0,.85)${calm ? `,0 0 60px ${T.hl}55` : ''}">${head}</div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:210px;background:linear-gradient(0deg,rgba(0,0,0,.92),transparent)"></div>
  <div style="position:absolute;left:60px;right:60px;bottom:90px;display:flex;align-items:center;gap:22px;color:#fff">
    ${LOGO}<div style="font-size:42px;font-weight:800;letter-spacing:5px">${brand}</div>
    <div style="flex:1;height:4px;background:${calm ? '#f3c969' : '#ff3b4d'};border-radius:2px;opacity:.8"></div>
    <div style="font-size:34px;font-weight:700;letter-spacing:3px;opacity:.85">${drack ? 'KISAH & ILMU' : 'FAKTA SERAM'}</div></div>
  </body></html>`;
  const b = await chromium.launch(); const p = await b.newPage({viewport: long ? {width: 1280, height: 720} : {width: 1080, height: 1920}});
  await p.setContent(html); await p.waitForTimeout(400);
  // kecilkan huruf bila baris terlebar melewati 940 px, supaya judul tidak terpotong di tepi
  await p.evaluate((maks) => {
    const j = document.getElementById('judul'), lebar = () => Math.max(...[...j.children].map(d => { const g = document.createRange(); g.selectNodeContents(d); return g.getBoundingClientRect().width; }));
    let f = parseFloat(getComputedStyle(j).fontSize); const w = lebar();
    if (w > maks) { f = Math.floor(f * maks / w); j.style.fontSize = f + 'px'; if (parseFloat(getComputedStyle(j).webkitTextStrokeWidth) > 0) j.style.webkitTextStrokeWidth = Math.round(f / 18) + 'px'; }
  }, long && !drack ? 480 : long ? 1140 : 940);
  await p.screenshot({path: process.argv[3], type: 'jpeg', quality: 90}); await b.close();
})();
