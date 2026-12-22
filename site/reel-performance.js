let reelPerformance = null;
let reelCheckpoint = "24h";
const reelNumber = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 1});
const reelColumns = [
  ["views", "Tayangan"], ["reach", "Jangkauan"], ["ig_reels_avg_watch_time", "Tonton rata-rata"],
  ["like_count", "Suka"], ["comments_count", "Komentar"], ["saved", "Simpan"],
  ["shares", "Bagikan"], ["follows", "Follower baru"],
];

function reelMetric(key, value) {
  if (!Number.isFinite(value)) return "—";
  return key === "ig_reels_avg_watch_time" ? reelNumber.format(value / 1000) + " dtk" : reelNumber.format(value);
}

function renderReelPerformance(view) {
  const card = el("section", "card reel-performance");
  card.append(cardHd("Performa Reel @drack.news", "Pengukuran 24 dan 72 jam sejak Reel tayang"));
  view.append(card);
  if (!reelPerformance) {
    card.append(el("p","hint","Data pengukuran Reel belum tersedia."));
    return;
  }
  const {windows, reels} = reelPerformance;
  const tabs = el("div", "seg");
  tabs.setAttribute("role", "group");
  tabs.setAttribute("aria-label", "Umur pengukuran Reel");
  for (const id of ["24h", "72h"]) {
    const button = el("button", null, id.slice(0,-1) + " jam");
    button.type = "button";
    button.dataset.checkpoint = id;
    button.setAttribute("aria-pressed", String(id === reelCheckpoint));
    button.onclick = () => {
      reelCheckpoint = id;
      render();
      document.querySelector('.reel-performance [data-checkpoint="' + id + '"]')?.focus();
    };
    tabs.append(button);
  }
  card.append(tabs);
  const [low, high] = windows[reelCheckpoint];
  const measured = reels.filter(r => r.checkpoints[reelCheckpoint]).length;
  card.append(el("p","hint",`${measured} dari ${reels.length} Reel di jurnal punya data pada umur ${low}–${high} jam. Tanda — berarti metrik belum tersedia.`));
  if (!reels.length) return;

  const newsByStory = new Map((NEWS?.items || []).map(item => [item.story, item]));
  const posts = new Map([...(IGL?.media || []), ...(IGAN?.media || [])].map(item => [String(item.id), item]));
  const rows = reels.map(reel => {
    const row = el("tr");
    const name = el("td", "t");
    const news = newsByStory.get(reel.story), live = posts.get(reel.id);
    const title = news?.title || live?.cap || (reel.story || "Reel").replace(/-\d{4}-\d{2}-\d{2}$/, "").replaceAll("-", " ");
    const url = live?.url || news?.permalink;
    if (url && /^https:\/\/(www\.)?instagram\.com\//.test(url)) {
      const link = el("a", null, title);
      link.href = url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      name.append(link);
    } else name.textContent = title;
    name.append(el("div","sub",whenTxt(reel.at)));
    const sample = reel.checkpoints[reelCheckpoint];
    const age = (Date.now() - Date.parse(reel.at)) / 3600000;
    const status = sample ? reelNumber.format(sample.age) + " jam"
      : age <= high ? "Menunggu data" : "Data tidak tersedia";
    const ageCell = el("td",null,status);
    if (sample) ageCell.title = "Diambil " + whenTxt(sample.at);
    row.append(name,ageCell);
    for (const [key] of reelColumns) row.append(el("td",null,reelMetric(key,sample?.metrics[key])));
    return row;
  });
  card.append(sortable([["","Reel"],["","Umur saat diukur"],...reelColumns.map(([, title]) => ["",title])], rows, "", () => {}));
}
