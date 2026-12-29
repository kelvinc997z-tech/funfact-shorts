let experimentIncidents = {};
let relatedVideoTracking;
const experimentIncidentStatus = {
  failed: "Gagal tayang",
  late: "Tayang terlambat",
  retrying: "Sedang dipulihkan",
  recovered: "Pulih · sudah tayang",
  blocked: "Perlu tindakan",
};
const experimentIncidentTime = new Intl.DateTimeFormat("id-ID", {
  timeZone: "Asia/Jakarta", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
});

function appendExperimentIncident(cell, day, type) {
  const incident = experimentIncidents[day + ":" + type];
  const label = experimentIncidentStatus[incident?.status];
  if (typeof label !== "string") return;
  const detail = el("div","ex-incident");
  detail.append(el("strong",null,label));
  if (incident.reason) detail.append(el("div","sub",incident.reason));
  if (incident.action) detail.append(el("div","sub",incident.action));
  for (const [key, text] of [["published_at","Tayang"],["updated_at","Diperbarui"]]) {
    const time = Date.parse(incident[key]);
    if (Number.isFinite(time)) detail.append(el("div","sub",text + " " + experimentIncidentTime.format(time) + " WIB"));
  }
  cell.append(detail);
}

let experimentData, experimentLoading = false, experimentChannel = "ig";
const experimentNumber = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 1});
const experimentMetrics = {
  ig: [["views","Tayangan"],["reach","Jangkauan"],["ig_reels_avg_watch_time","Detik tonton"],["saved_rate","Simpan / jangkauan (%)"],["shares_rate","Bagikan / jangkauan (%)"]],
  youtube: [["views","Tayangan"],["likes","Suka"],["comments","Komentar"]],
};

function experimentValue(metric, value) {
  return typeof value !== "number" ? "—" : experimentNumber.format(metric === "ig_reels_avg_watch_time" ? value / 1000 : value);
}

function experimentMedian(values) {
  values.sort((a,b) => a-b);
  const middle = Math.floor(values.length / 2);
  return values.length % 2 ? values[middle] : (values[middle - 1] + values[middle]) / 2;
}

function renderExperiment(view) {
  if (!experimentData) {
    view.append(el("div","empty",experimentLoading ? "Memuat uji pembuka…" : "Data uji pembuka sedang dimuat."));
    if (!experimentLoading) fetchExperiment();
    return;
  }
  const {channels, rows} = experimentData;
  const card = el("section","card");
  const heading = el("div","hd");
  heading.append(el("h2",null,"Uji dua detik pembuka"),el("div","sub","23 Des 2026–5 Jan 2027 · 7 slot per varian, per kanal"));
  card.append(heading);
  const tabs = el("div","seg");
  tabs.setAttribute("role","group");
  tabs.setAttribute("aria-label","Pilih kanal");
  for (const [id, channel] of Object.entries(channels)) {
    const button = el("button",null,channel.name);
    button.type = "button";
    button.dataset.channel = id;
    button.setAttribute("aria-pressed",String(id === experimentChannel));
    button.onclick = () => {
      experimentChannel = id;
      view.replaceChildren();
      renderExperiment(view);
      view.querySelector('[data-channel="' + id + '"]').focus();
    };
    tabs.append(button);
  }
  card.append(tabs);
  const channel = channels[experimentChannel];
  const series = rows.filter(row => row.channel === experimentChannel);
  const metrics = experimentMetrics[experimentChannel === "ig" ? "ig" : "youtube"];
  card.append(el("p","sub",channel.time + " WIB · A " + channel.A + " · B " + channel.B));
  const summaries = el("div","ex-summaries");
  for (const hours of ["24","72"]) {
    const group = el("section","ex-summary");
    group.append(el("h3",null,hours + " jam"));
    for (const variant of ["A","B"]) {
      const samples = series.filter(r => r.variant === variant && r.samples[hours]).map(r => r.samples[hours]);
      const line = el("div","ex-variant");
      line.append(el("strong",null,variant + " · " + samples.length + "/7 hasil"));
      for (const [key,label] of metrics) {
        const values = samples.map(s => s.metrics[key]).filter(v => typeof v === "number");
        line.append(el("div","sub",label + " " + (values.length ? experimentValue(key,experimentMedian(values)) + " (n=" + values.length + ")" : "—")));
      }
      group.append(line);
    }
    summaries.append(group);
  }
  card.append(summaries,el("p","sub", "Median per varian. Umur dihitung sejak tayang, dengan toleransi tiga jam. Video yang meleset lebih dari 15 menit dari slot dikeluarkan. Pergantian topik bisa memengaruhi hasil."));
  if (experimentChannel !== "ig") card.append(el("p","sub","Shown in feed dan Stayed to watch belum tersedia dari sumber otomatis."));
  const scroll = el("div","ex-scroll");
  const table = el("table","tbl");
  const head = el("thead"), headers = el("tr"), body = el("tbody");
  for (const title of ["Tanggal","Varian","Video","24 jam","72 jam"]) {
    const th = el("th",null,title);
    th.scope = "col";
    headers.append(th);
  }
  head.append(headers);
  for (const row of series) {
    const tr = el("tr");
    const date = new Date(row.day + "T12:00:00+07:00");
    const dateLabel = new Intl.DateTimeFormat("id-ID",{day:"numeric",month:"short",timeZone:"Asia/Jakarta"}).format(date);
    tr.append(el("td",null,dateLabel),el("td",null,row.variant));
    const video = el("td");
    if (row.url && /^https:\/\/(www\.instagram\.com|youtube\.com)\//.test(row.url)) {
      const a = el("a",null,"Lihat video");
      a.href = row.url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      video.append(a);
    } else {
      const passed = Date.now() > Date.parse(row.day + "T" + channel.time + ":00+07:00");
      video.textContent = row.published ? "Tayang" : passed ? "Varian belum terverifikasi" : "Menunggu slot";
    }
    if (row.on_time === false) video.append(el("div","sub","Di luar slot uji"));
    appendExperimentIncident(video, row.day, row.channel);
    tr.append(video);
    for (const hours of ["24","72"]) {
      const sample = row.samples[hours];
      const cell = el("td",null,sample ? experimentNumber.format(sample.age) + " jam sejak tayang" : "");
      if (sample) {
        for (const [key,label] of metrics) cell.append(el("div","sub",label + " " + experimentValue(key,sample.metrics[key])));
      } else {
        const due = Date.parse(row.published || row.day + "T" + channel.time + ":00+07:00") + (+hours + 3) * 3600000;
        cell.textContent = row.on_time === false ? "Di luar slot uji" : Date.now() > due ? "Data tidak tersedia" : "Menunggu pengukuran";
      }
      tr.append(cell);
    }
    body.append(tr);
  }
  table.append(head,body);
  scroll.append(table);
  card.append(scroll);
  view.append(card);
  if (experimentChannel === "kokoh" && relatedVideoTracking) renderRelatedVideoTracking(view, relatedVideoTracking);
}

function renderRelatedVideoTracking(view, data) {
  const card = el("section","card");
  card.append(el("h2",null,"Short Batas AI → video reguler"),el("p","sub",data.note));
  const table = el("table");
  const header = el("tr");
  for (const label of ["Video","Usia Short","Impresi","CTR","Retensi 30 detik"]) header.append(el("th",null,label));
  table.append(header);
  for (const video of data.videos) for (const hours of [24,72]) {
    const sample = video.samples[String(hours)];
    const row = el("tr");
    for (const value of [video.label,hours+" jam",sample?.impressions ?? "—",sample?.ctr == null ? "—" : experimentNumber.format(sample.ctr)+"%",sample?.retention_30 == null ? "—" : experimentNumber.format(sample.retention_30)+"%"]) row.append(el("td",null,String(value)));
    table.append(row);
  }
  const wrap = el("div","table-wrap");
  wrap.append(table);
  card.append(wrap);
  view.append(card);
}

async function fetchExperiment() {
  if (experimentLoading) return;
  experimentLoading = true;
  const [data, incidents, tracking] = await Promise.all([
    dataJson("data/experiment.json"),
    dataJson("data/experiment-incidents.json"),
    dataJson("data/kokoh-related-tracking.json"),
  ]);
  if (tracking?.videos) relatedVideoTracking = tracking;
  if (incidents && typeof incidents === "object") experimentIncidents = incidents;
  experimentLoading = false;
  if (data?.channels && Array.isArray(data.rows)) experimentData = data;
  if (tab !== "eksperimen") return;
  const view = document.querySelector("#view");
  view.replaceChildren();
  if (experimentData) renderExperiment(view);
  else {
    const retry = el("button","btn","Coba lagi");
    retry.onclick = fetchExperiment;
    view.append(el("p","empty","Data uji pembuka belum dapat dimuat."), retry);
  }
}
