const state = {
  thesisId: null,
  workId: null,
  tableId: null,
  query: "",
  atlasFilters: new Set(["PNAS 2024", "CADB appendix"]),
};

const colorByDataset = {
  "PNAS 2024": "#8a4d22",
  "CADB appendix": "#5f7464",
};

const colorByEnvironment = {
  highland: "#8a4d22",
  midland: "#5f7464",
  coast: "#9f6467",
};

function formatNumber(value, digits = 0) {
  if (value === null || value === undefined || value === "") return "NA";
  const number = Number(value);
  if (Number.isNaN(number)) return String(value);
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  }).format(number);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function titleCase(label) {
  return String(label)
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function workById(data, id) {
  return data.works.find((work) => work.id === id);
}

function thesisById(data, id) {
  return data.theses.find((thesis) => thesis.id === id);
}

function line(x1, y1, x2, y2, klass = "chart-gridline") {
  return `<line class="${klass}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"></line>`;
}

function text(x, y, value, anchor = "start", extra = "") {
  return `<text class="chart-label ${extra}" x="${x}" y="${y}" text-anchor="${anchor}">${escapeHtml(value)}</text>`;
}

function xScale(value, min, max, width, left, right) {
  if (max === min) return left + (width - left - right) / 2;
  return left + ((value - min) / (max - min)) * (width - left - right);
}

function yScale(value, min, max, height, top, bottom) {
  if (max === min) return top + (height - top - bottom) / 2;
  return height - bottom - ((value - min) / (max - min)) * (height - top - bottom);
}

function renderHero(data) {
  document.getElementById("overview-title").textContent = data.overview.title;
  document.getElementById("overview-dek").textContent = data.overview.dek;
  document.getElementById("overview-lede").textContent = data.overview.lede;

  document.getElementById("hero-stats").innerHTML = data.hero_stats
    .map(
      (item) => `
        <article class="stat-card">
          <span class="stat-value">${escapeHtml(item.value)}</span>
          <span class="stat-label">${escapeHtml(item.label)}</span>
          <p class="stat-note">${escapeHtml(item.note)}</p>
        </article>
      `,
    )
    .join("");
}

function renderThesisSection(data) {
  const thesisTabs = document.getElementById("thesis-tabs");
  thesisTabs.innerHTML = data.theses
    .map(
      (thesis) => `
        <button data-thesis="${escapeHtml(thesis.id)}" class="${state.thesisId === thesis.id ? "active" : ""}">
          ${escapeHtml(thesis.title)}
        </button>
      `,
    )
    .join("");

  thesisTabs.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      state.thesisId = button.dataset.thesis;
      renderThesisSection(data);
      renderTimeline(data);
    });
  });

  const thesis = thesisById(data, state.thesisId);
  const relatedWorks = thesis.work_ids.map((id) => workById(data, id)).filter(Boolean);

  document.getElementById("thesis-card").innerHTML = `
    <h3>${escapeHtml(thesis.title)}</h3>
    <p class="card-deck">${escapeHtml(thesis.deck)}</p>
    <p class="card-body">${escapeHtml(thesis.body)}</p>
  `;

  document.getElementById("thesis-evidence").innerHTML = thesis.evidence
    .map(
      (item) => `
        <article class="evidence-item">
          <p>${escapeHtml(item)}</p>
        </article>
      `,
    )
    .join("");

  document.getElementById("thesis-works").innerHTML = relatedWorks
    .map(
      (work) => `
        <article class="work-chip ${state.workId === work.id ? "active" : ""}" data-work="${escapeHtml(work.id)}" tabindex="0">
          <p class="eyebrow">${escapeHtml(work.year)} / ${escapeHtml(work.format)}</p>
          <h4>${escapeHtml(work.short_title)}</h4>
          <p>${escapeHtml(work.key_message)}</p>
        </article>
      `,
    )
    .join("");

  document.querySelectorAll("#thesis-works .work-chip").forEach((node) => {
    node.addEventListener("click", () => {
      state.workId = node.dataset.work;
      renderThesisSection(data);
      renderTimeline(data);
    });
  });
}

function renderTimeline(data) {
  const works = [...data.works].sort((a, b) => a.year - b.year);
  const width = 920;
  const height = 260;
  const left = 34;
  const right = 34;
  const top = 32;
  const bottom = 34;
  const years = works.map((work) => work.year);
  const themeBands = {
    embodiment: 72,
    methods: 138,
    violence: 204,
  };

  const bandForWork = (work) => {
    if (work.themes.includes("methods") || work.themes.includes("remote sensing")) return themeBands.methods;
    if (work.themes.includes("violence") || work.themes.includes("gender")) return themeBands.violence;
    return themeBands.embodiment;
  };

  let svg = `<h3 class="chart-title">Figure 1. Corpus trajectory</h3>
    <p class="chart-caption">Click any point to open the work. The active thesis changes which projects are foregrounded.</p>
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Research timeline">
      ${line(left, themeBands.embodiment, width - right, themeBands.embodiment)}
      ${line(left, themeBands.methods, width - right, themeBands.methods)}
      ${line(left, themeBands.violence, width - right, themeBands.violence)}
      ${text(8, themeBands.embodiment + 4, "Embodiment")}
      ${text(8, themeBands.methods + 4, "Method")}
      ${text(8, themeBands.violence + 4, "Conflict")}
  `;

  years.forEach((year) => {
    const x = xScale(year, Math.min(...years), Math.max(...years), width, left + 18, right + 18);
    svg += line(x, top, x, height - bottom, "chart-gridline");
    svg += text(x, height - 10, year, "middle");
  });

  const activeThesis = thesisById(data, state.thesisId);
  works.forEach((work, index) => {
    const x = xScale(work.year, Math.min(...years), Math.max(...years), width, left + 18, right + 18);
    const y = bandForWork(work) + (index % 2 === 0 ? -12 : 12);
    const active = state.workId === work.id;
    const inThesis = activeThesis.work_ids.includes(work.id);
    const radius = active ? 10 : inThesis ? 8 : 6;
    const fill = active ? "#1d1a16" : inThesis ? "#8a4d22" : "#c57c4d";
    svg += `
      <g data-work="${escapeHtml(work.id)}" class="timeline-node" style="cursor:pointer">
        <circle cx="${x}" cy="${y}" r="${radius}" fill="${fill}" fill-opacity="${active || inThesis ? 0.92 : 0.58}"></circle>
        ${text(x, y - 16, work.short_title, "middle")}
      </g>
    `;
  });

  svg += "</svg>";
  const host = document.getElementById("timeline-chart");
  host.innerHTML = svg;
  host.querySelectorAll("[data-work]").forEach((node) => {
    node.addEventListener("click", () => {
      state.workId = node.dataset.work;
      renderThesisSection(data);
      renderTimeline(data);
    });
  });

  const work = workById(data, state.workId);
  document.getElementById("work-detail").innerHTML = `
    <p class="eyebrow">${escapeHtml(work.year)} / ${escapeHtml(work.format)}</p>
    <h3>${escapeHtml(work.title)}</h3>
    <p class="card-deck">${escapeHtml(work.confidence)}</p>
    <p class="card-body">${escapeHtml(work.key_message)}</p>
    <p class="work-meta"><strong>Themes:</strong> ${escapeHtml(work.themes.join(", "))}</p>
    <p class="work-meta"><strong>Sources:</strong> ${work.source_paths
      .map((path) => `<a href="../${encodeURI(path)}">${escapeHtml(path)}</a>`)
      .join(" · ")}</p>
  `;
}

function renderAtlasControls(data) {
  const datasets = [...new Set(data.visuals.violence_atlas.map((point) => point.dataset))];
  const host = document.getElementById("atlas-controls");
  host.innerHTML = datasets
    .map(
      (label) => `
        <button data-filter="${escapeHtml(label)}" class="${state.atlasFilters.has(label) ? "active" : ""}">
          ${escapeHtml(label)}
        </button>
      `,
    )
    .join("");

  host.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      const label = button.dataset.filter;
      if (state.atlasFilters.has(label)) {
        state.atlasFilters.delete(label);
      } else {
        state.atlasFilters.add(label);
      }
      if (state.atlasFilters.size === 0) {
        state.atlasFilters.add(label);
      }
      renderEvidence(data);
    });
  });
}

function renderViolenceAtlas(data) {
  const points = data.visuals.violence_atlas.filter((point) => state.atlasFilters.has(point.dataset));
  const width = 920;
  const height = 410;
  const left = 44;
  const right = 30;
  const top = 30;
  const bottom = 36;

  const lonMin = Math.min(...points.map((point) => point.longitude));
  const lonMax = Math.max(...points.map((point) => point.longitude));
  const latMin = Math.min(...points.map((point) => point.latitude));
  const latMax = Math.max(...points.map((point) => point.latitude));

  let svg = `<h3 class="chart-title">Figure 2. Violence atlas</h3>
    <p class="chart-caption">Site-level trauma observations from the PNAS synthesis and the CADB appendix. Radius tracks trauma rate when available.</p>
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Violence atlas">
      ${line(left, top, left, height - bottom, "chart-axis")}
      ${line(left, height - bottom, width - right, height - bottom, "chart-axis")}
      ${text(left, 18, "Latitude")}
      ${text(width - right, height - 8, "Longitude", "end")}
  `;

  for (let step = 0; step <= 4; step += 1) {
    const x = left + ((width - left - right) * step) / 4;
    const y = top + ((height - top - bottom) * step) / 4;
    svg += line(x, top, x, height - bottom);
    svg += line(left, y, width - right, y);
    const lon = lonMin + ((lonMax - lonMin) * step) / 4;
    const lat = latMax - ((latMax - latMin) * step) / 4;
    svg += text(x, height - 14, lon.toFixed(1), "middle");
    svg += text(left - 8, y + 4, lat.toFixed(1), "end");
  }

  svg += points
    .map((point) => {
      const cx = xScale(point.longitude, lonMin, lonMax, width, left, right);
      const cy = yScale(point.latitude, latMin, latMax, height, top, bottom);
      const hasRate = point.trauma_rate !== null && point.trauma_rate !== undefined;
      const radius = hasRate ? Math.max(4, Math.min(13, 3 + point.trauma_rate / 8)) : 5;
      const fill = colorByDataset[point.dataset] || "#c57c4d";
      const label = `${point.site} · ${point.dataset} · ${point.region ?? "Unknown region"} · ${hasRate ? `${point.trauma_rate.toFixed(1)}% trauma` : "rate unavailable"}`;
      return `
        <g>
          <title>${escapeHtml(label)}</title>
          <circle cx="${cx}" cy="${cy}" r="${radius}" fill="${fill}" fill-opacity="0.72"></circle>
        </g>
      `;
    })
    .join("");

  const legendY = 28;
  Object.entries(colorByDataset).forEach(([label, fill], index) => {
    const legendX = width - right - 230 + index * 110;
    svg += `<circle cx="${legendX}" cy="${legendY}" r="6" fill="${fill}"></circle>`;
    svg += text(legendX + 12, legendY + 4, label);
  });

  svg += "</svg>";
  document.getElementById("violence-chart").innerHTML = svg;
}

function renderClimateChart(data) {
  const points = data.visuals.climate_points;
  const width = 440;
  const height = 330;
  const left = 46;
  const right = 18;
  const top = 30;
  const bottom = 38;
  const xMin = Math.min(...points.map((point) => point.midpoint));
  const xMax = Math.max(...points.map((point) => point.midpoint));
  const yMin = 0;
  const yMax = Math.max(...points.map((point) => point.trauma_rate)) + 4;

  let svg = `<h3 class="chart-title">Figure 3. Climate and trauma</h3>
    <p class="chart-caption">Midpoint dates against trauma frequency from the Quaternary Research supplement.</p>
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Climate and trauma scatterplot">
      ${line(left, top, left, height - bottom, "chart-axis")}
      ${line(left, height - bottom, width - right, height - bottom, "chart-axis")}
      ${text(left, 18, "Trauma %")}
      ${text(width - right, height - 10, "Midpoint year", "end")}
  `;

  for (let step = 0; step <= 4; step += 1) {
    const yValue = (yMax * step) / 4;
    const y = yScale(yValue, yMin, yMax, height, top, bottom);
    svg += line(left, y, width - right, y);
    svg += text(left - 8, y + 4, yValue.toFixed(0), "end");
  }

  points.forEach((point) => {
    const cx = xScale(point.midpoint, xMin, xMax, width, left, right);
    const cy = yScale(point.trauma_rate, yMin, yMax, height, top, bottom);
    const fill = colorByEnvironment[point.environment] || "#c57c4d";
    svg += `
      <g>
        <title>${escapeHtml(`${point.region} · ${point.site} · ${point.trauma_rate}% trauma · precipitation ${point.precipitation}`)}</title>
        <circle cx="${cx}" cy="${cy}" r="5.5" fill="${fill}" fill-opacity="0.74"></circle>
      </g>
    `;
  });

  ["highland", "midland", "coast"].forEach((label, index) => {
    const x = left + index * 110;
    const y = 18;
    svg += `<circle cx="${x}" cy="${y}" r="5" fill="${colorByEnvironment[label]}"></circle>`;
    svg += text(x + 10, y + 4, label);
  });

  svg += "</svg>";
  document.getElementById("climate-chart").innerHTML = svg;
}

function renderSurveyChart(data) {
  const rows = data.visuals.survey_participants;
  const width = 440;
  const height = 330;
  const left = 54;
  const right = 22;
  const top = 20;
  const bottom = 34;
  const maxValue = Math.max(...rows.map((row) => Math.max(row.confirmed_sites, row.feature_marks)));

  let svg = `<h3 class="chart-title">Figure 4. Survey labor and yield</h3>
    <p class="chart-caption">Confirmed known-site hits versus total feature marks per participant.</p>
    <svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Survey performance bars">
      ${line(left, top, left, height - bottom, "chart-axis")}
      ${line(left, height - bottom, width - right, height - bottom, "chart-axis")}
  `;

  rows.forEach((row, index) => {
    const y = top + 20 + index * 22;
    const confirmedWidth = ((width - left - right) * row.confirmed_sites) / maxValue;
    const featureWidth = ((width - left - right) * row.feature_marks) / maxValue;
    svg += text(left - 10, y + 9, `P${row.participant}`, "end");
    svg += `<rect x="${left}" y="${y - 7}" width="${featureWidth}" height="6" rx="3" fill="#d4c5b0"></rect>`;
    svg += `<rect x="${left}" y="${y + 2}" width="${confirmedWidth}" height="7" rx="3.5" fill="#8a4d22"></rect>`;
  });

  svg += text(left, 18, `Known hits total: ${data.visuals.survey_summary.sites_found_by_any_participant}`);
  svg += text(width - right, 18, `Feature marks: ${data.visuals.survey_summary.total_feature_marks}`, "end");
  svg += "</svg>";
  document.getElementById("survey-chart").innerHTML = svg;
}

function renderEvidence(data) {
  renderAtlasControls(data);
  renderViolenceAtlas(data);
  renderClimateChart(data);
  renderSurveyChart(data);
}

function renderDatasets(data) {
  document.getElementById("dataset-cards").innerHTML = data.datasets
    .map(
      (dataset) => `
        <article class="dataset-card">
          <p class="eyebrow">${escapeHtml(dataset.title)}</p>
          <h4>${escapeHtml(dataset.subtitle)}</h4>
          <p>${escapeHtml(dataset.question)}</p>
          <div class="dataset-meta">
            <span class="meta-chip">${escapeHtml(formatNumber(dataset.record_count))} rows</span>
            <span class="meta-chip sage">${escapeHtml(formatNumber(dataset.field_count))} fields</span>
          </div>
          <p class="dataset-note">${escapeHtml(dataset.notes)}</p>
          <p class="dataset-note"><strong>Key fields:</strong> ${escapeHtml(dataset.key_fields.join(", "))}</p>
          <p class="work-meta"><a href="../${encodeURI(dataset.source_path)}">${escapeHtml(dataset.source_path)}</a></p>
        </article>
      `,
    )
    .join("");
}

function renderTable(data) {
  const select = document.getElementById("table-select");
  if (!select.options.length) {
    select.innerHTML = data.table_views
      .map((view) => `<option value="${escapeHtml(view.id)}">${escapeHtml(view.label)}</option>`)
      .join("");
    select.value = state.tableId;
    select.addEventListener("change", () => {
      state.tableId = select.value;
      renderTable(data);
    });
    document.getElementById("table-search").addEventListener("input", (event) => {
      state.query = event.target.value.toLowerCase();
      renderTable(data);
    });
  }

  const view = data.table_views.find((item) => item.id === state.tableId);
  const rows = view.rows.filter((row) => {
    if (!state.query) return true;
    return Object.values(row).some((value) => String(value ?? "").toLowerCase().includes(state.query));
  });

  document.getElementById("table-meta").innerHTML = `
    <p>${escapeHtml(view.description)} Showing ${escapeHtml(formatNumber(Math.min(rows.length, 25)))} of ${escapeHtml(formatNumber(rows.length))} filtered rows.</p>
  `;

  document.getElementById("table-head").innerHTML = `<tr>${view.columns
    .map((column) => `<th>${escapeHtml(titleCase(column))}</th>`)
    .join("")}</tr>`;

  document.getElementById("table-body").innerHTML = rows
    .slice(0, 25)
    .map(
      (row) => `
        <tr>
          ${view.columns
            .map((column) => `<td>${escapeHtml(row[column] ?? "NA")}</td>`)
            .join("")}
        </tr>
      `,
    )
    .join("");
}

function renderSources(data) {
  document.getElementById("source-notes").innerHTML = data.source_notes
    .map(
      (note) => `
        <article class="dataset-card">
          <p class="margin-label">${escapeHtml(note.label)}</p>
          <p>${escapeHtml(note.detail)}</p>
        </article>
      `,
    )
    .join("");

  document.getElementById("source-files").innerHTML = data.source_files
    .map(
      (path) => `<li><a href="../${encodeURI(path)}">${escapeHtml(path)}</a></li>`,
    )
    .join("");
}

function boot(data) {
  state.thesisId = data.theses[0].id;
  state.workId = data.works[data.works.length - 1].id;
  state.tableId = data.table_views[0].id;

  renderHero(data);
  renderThesisSection(data);
  renderTimeline(data);
  renderEvidence(data);
  renderDatasets(data);
  renderTable(data);
  renderSources(data);
}

if (window.__SITE_DATA__) {
  boot(window.__SITE_DATA__);
} else {
  fetch("./data/site-data.json")
    .then((response) => response.json())
    .then(boot)
    .catch((error) => {
      document.body.innerHTML = `<pre style="padding:24px;font-family:monospace">Failed to load site data.\n${escapeHtml(error.message)}</pre>`;
    });
}
