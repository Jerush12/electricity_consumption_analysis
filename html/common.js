// common.js - shared helpers for all pages

function makePlaceholderSVG(label){
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='360'>
  <rect width='100%' height='100%' fill='#0b1220'/>
  <text x='50%' y='45%' dominant-baseline='middle' text-anchor='middle' fill='#44576f' font-size='26'>Image not available</text>
  <text x='50%' y='60%' dominant-baseline='middle' text-anchor='middle' fill='#2b3b4a' font-size='18'>${label}</text>
  </svg>`;
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

function loadFigureInto(elementId, src, caption){
  const container = document.getElementById(elementId);
  if(!container) return;
  container.innerHTML = '';
  const figure = document.createElement('figure');
  figure.className = 'figure-card';
  const img = document.createElement('img');
  img.alt = caption;
  img.loading = 'lazy';

  // Try HEAD then set src; fallback to placeholder
  fetch(src, {method:'HEAD'}).then(resp=>{
    if(resp.ok){
      img.src = src;
    } else {
      img.src = makePlaceholderSVG(caption);
      img.classList.add('placeholder');
    }
  }).catch(err=>{
    img.src = makePlaceholderSVG(caption);
    img.classList.add('placeholder');
  });

  const figcap = document.createElement('figcaption');
  figcap.textContent = caption;
  figure.appendChild(img);
  figure.appendChild(figcap);
  container.appendChild(figure);
}

function loadCSVIntoTable(csvPath, containerId, maxRows=50){
  const container = document.getElementById(containerId);
  if(!container) return;
  container.innerHTML = 'Loading...';
  fetch(csvPath).then(r => {
    if(!r.ok) throw new Error('404');
    return r.text();
  }).then(txt => {
    const lines = txt.trim().split(/\r?\n/);
    if(lines.length < 1){ container.textContent = 'Empty file'; return; }
    const header = lines.shift().split(',');
    const table = document.createElement('table');
    table.className = 'data-table';
    const thead = table.createTHead();
    const thr = thead.insertRow();
    header.forEach(h=>{
      const th = document.createElement('th'); th.textContent = h; thr.appendChild(th);
    });
    const tbody = table.createTBody();
    lines.slice(0, maxRows).forEach(line => {
      const cols = line.split(',');
      const tr = tbody.insertRow();
      for(let i=0;i<header.length;i++){
        const td = tr.insertCell();
        td.textContent = cols[i] ? cols[i].replace(/^"|"$/g,'') : '';
      }
    });
    container.innerHTML = '';
    container.appendChild(table);
  }).catch(err => {
    container.innerHTML = `<div class="muted">Table not available (file missing or blocked by browser). Serve via HTTP or check: ${csvPath}</div>`;
  });
}

// Try compute thresholds (Q1, Q3) from hourly_avg CSV
function computeThresholdsFromHourly(csvPath){
  return fetch(csvPath).then(r => {
    if(!r.ok) return null;
    return r.text();
  }).then(txt => {
    const lines = txt.trim().split(/\r?\n/);
    if(lines.length < 2) return null;
    const header = lines[0].split(',');
    // try to pick the column with numeric values (e.g. Global_active_power)
    const rows = lines.slice(1).map(l => l.split(','));
    const numericCols = header.map((h, idx) => {
      return rows.map(r => parseFloat(r[idx])).filter(v => !isNaN(v));
    });
    // choose the column with most numeric values
    let bestIdx = -1, bestCount = 0;
    numericCols.forEach((col, idx) => { if(col.length > bestCount){ bestCount = col.length; bestIdx = idx; }});
    if(bestIdx < 0) return null;
    const vals = numericCols[bestIdx].sort((a,b)=>a-b);
    const q1 = vals[Math.floor(vals.length * 0.25)];
    const q3 = vals[Math.floor(vals.length * 0.75)];
    return {low: q1, med: q3};
  }).catch(()=> null);
}
