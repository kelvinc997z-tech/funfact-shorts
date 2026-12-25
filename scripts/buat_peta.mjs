// Membuat src/data/peta.json: garis pantai dari Natural Earth (domain publik) yang sudah diproyeksikan ke kanvas 1920x1080.
// Hanya dijalankan saat peta perlu diubah: npm i --no-save world-atlas d3-geo topojson-client && node scripts/buat_peta.mjs
import fs from 'node:fs';
import {createRequire} from 'node:module';
const req = createRequire(process.env.PETA_MODUL ? process.env.PETA_MODUL + '/' : import.meta.url);
const d3 = await import(req.resolve('d3-geo')), topo = await import(req.resolve('topojson-client'));
const land = (f) => { const t = JSON.parse(fs.readFileSync(req.resolve(`world-atlas/${f}.json`))); const g = topo.feature(t, t.objects.land);
  const poli = (g.features || [g]).flatMap((x) => (x.geometry || x).type === 'Polygon' ? [(x.geometry || x).coordinates] : (x.geometry || x).coordinates);
  // cincin yang arahnya terbalik dianggap menutup seluruh bumi oleh d3, jadi dibuang
  return {type: 'MultiPolygon', coordinates: poli.filter((c) => d3.geoArea({type: 'Polygon', coordinates: c}) < 2 * Math.PI)}; };
const bulat = (s) => s.replace(/-?\d+\.\d+/g, (x) => String(Math.round(x * 10) / 10));
const kotak = (b) => ({type: 'MultiPoint', coordinates: [[b[0], b[1]], [b[2], b[3]]]});

const jawa = d3.geoMercator().fitExtent([[0, 0], [1920, 1080]], kotak([104.6, -10.9, 115.4, -5.2])).clipExtent([[-40, -40], [1960, 1120]]);
const sulut = d3.geoMercator().fitExtent([[0, 0], [1920, 1080]], kotak([118.2, -0.6, 132, 7.2])).clipExtent([[-40, -40], [1960, 1120]]);
const laut = d3.geoAzimuthalEqualArea().rotate([-88, 30]).scale(585).translate([960, 445]).clipAngle(90).clipExtent([[-40, -40], [1960, 1120]]);
const titik = (p, o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, p(v).map((x) => Math.round(x * 10) / 10)]));
const grid = d3.geoGraticule().step([15, 15])();
const hasil = {
  jawa: {darat: bulat(d3.geoPath(jawa)(land('land-10m'))), titik: titik(jawa, {
    parangtritis: [110.33, -8.02], pangandaran: [108.66, -7.70], yogyakarta: [110.37, -7.80], gempa2006: [107.42, -9.28]})},
  samudra: {darat: bulat(d3.geoPath(laut)(land('land-110m'))), garis: bulat(d3.geoPath(laut)(grid)),
    jalur: [[72, -56], [84, -58], [96, -55]].map((a) => bulat(d3.geoPath(laut)({type: 'LineString', coordinates: d3.geoInterpolate ? Array.from({length: 41}, (_, i) => d3.geoInterpolate(a, [109.5, -8.4])(i / 40)) : []}))),
    titik: titik(laut, {badai: [84, -57], jawa: [109.8, -8.2], antartika: [84, -73], samudra: [78, -30]})},
  sangihe: {darat: bulat(d3.geoPath(sulut)(land('land-10m'))), titik: titik(sulut, {
    bitung: [125.19, 1.44], kawio: [125.087, 4.677], banua: [125.491, 3.138], manado: [124.84, 1.49], filipina: [125.3, 6.9], sulawesi: [123.4, 0.75], laut: [121.6, 3.6]})},
};
fs.mkdirSync('src/data', {recursive: true}); fs.writeFileSync('src/data/peta.json', JSON.stringify(hasil));
console.log(Object.entries(hasil).map(([k, v]) => `${k} ${v.darat.length}`), JSON.stringify(hasil.jawa.titik), JSON.stringify(hasil.samudra.titik));
