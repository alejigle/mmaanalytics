const data = window.UFC_PROJECT_DATA;

const methodColors = {
  "KO/TKO": "#c4162a",
  Submission: "#111111",
  Decision: "#8d8d8d",
  Final: "#c4162a",
  Scheduled: "#111111",
  "In Progress": "#8f1020",
  Postponed: "#8d8d8d",
  Canceled: "#cccccc",
  Other: "#cccccc",
};

const formatPercent = (value) => `${Number(value).toFixed(1)}%`;
const allValue = "__all__";
const isEspnAnalytics = () => data.analyticsMode === "espn_schedule";
const isActivityFighterMode = () => ["espn_activity", "featured_active"].includes(data.topFightersMode);

function dateOnly(value) {
  return value ? String(value).slice(0, 10) : "unknown";
}

function uniqueCount(rows, key) {
  return new Set(rows.map((row) => row[key]).filter(Boolean)).size;
}

function topStatusGroups(rows, limit = 4) {
  return Object.entries(groupBy(rows, "method_group"))
    .map(([name, groupRows]) => ({ name, count: groupRows.length }))
    .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name))
    .slice(0, limit)
    .map((row) => row.name);
}

function initials(name) {
  return String(name || "?")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();
}

function barWidth(value, max = 100) {
  return `${Math.max(0, Math.min(100, (Number(value || 0) / max) * 100))}%`;
}

function groupBy(rows, key) {
  return rows.reduce((acc, row) => {
    const value = row[key] ?? "Unknown";
    acc[value] = acc[value] || [];
    acc[value].push(row);
    return acc;
  }, {});
}

function average(rows, key) {
  if (!rows.length) return 0;
  return rows.reduce((sum, row) => sum + Number(row[key] || 0), 0) / rows.length;
}

function sumBool(rows, key) {
  return rows.reduce((sum, row) => sum + (row[key] ? 1 : 0), 0);
}

function currentFilters() {
  return {
    year: document.getElementById("year-filter")?.value || allValue,
    weightClass: document.getElementById("weight-filter")?.value || allValue,
    methodGroup: document.getElementById("method-filter")?.value || allValue,
    country: document.getElementById("country-filter")?.value || allValue,
  };
}

function filteredFights() {
  const filters = currentFilters();
  return data.fights.filter((fight) => {
    const yearMatch = filters.year === allValue || String(fight.event_year) === filters.year;
    const weightMatch = filters.weightClass === allValue || fight.weight_class === filters.weightClass;
    const methodMatch = filters.methodGroup === allValue || fight.method_group === filters.methodGroup;
    const countryMatch = filters.country === allValue || fight.event_country === filters.country;
    return yearMatch && weightMatch && methodMatch && countryMatch;
  });
}

function populateSelect(id, values, label) {
  const element = document.getElementById(id);
  element.innerHTML = [
    `<option value="${allValue}">All ${label}</option>`,
    ...values.map((value) => `<option value="${value}">${value}</option>`),
  ].join("");
  element.addEventListener("change", updateFilteredDashboard);
}

function renderFilterControls() {
  populateSelect("year-filter", data.filters.years, "Years");
  populateSelect("weight-filter", data.filters.weightClasses, "Weight Classes");
  populateSelect("method-filter", data.filters.methodGroups, "Statuses");
  populateSelect("country-filter", data.filters.countries, "Countries");
}

function renderKpis() {
  const summary = data.summary;
  const espnSummary = data.espn?.summary || {};
  const sourceLabel = isEspnAnalytics() ? "ESPN historical/current layer + DuckDB warehouse" : data.generatedFrom;
  const kpis = [
    ["Analytics Fights", summary.fights],
    ["Fighters", summary.fighters],
    ["Active Fighters", summary.activeFighters],
    ["Events w/ Fights", summary.events],
    ["ESPN Fights", espnSummary.fights || 0],
    ["ESPN Events", espnSummary.events || 0],
    ["Deep Stats Fights", summary.deepStatsFights || 0],
    ["Coverage Through", summary.coverageThroughDate || "N/A"],
    ["Deep Finish Rate", formatPercent(summary.finishRate)],
    ["Title Fights", summary.titleFights],
  ];

  document.getElementById("generated-from").textContent = sourceLabel;
  document.getElementById("kpi-grid").innerHTML = kpis
    .map(([label, value]) => `<article class="kpi-card"><strong>${value}</strong><span>${label}</span></article>`)
    .join("");
}

function renderCurrentLayer() {
  const summary = data.summary;
  const freshnessValues = [
    ["Latest Completed", summary.latestEventDate || "Unknown"],
    ["Days Since", summary.daysSinceLatestEvent ?? "N/A"],
    ["Freshness", summary.freshnessStatus || "unknown"],
    ["Coverage Through", summary.coverageThroughDate || "N/A"],
  ];
  document.getElementById("freshness-stats").innerHTML = freshnessValues
    .map(([label, value]) => `<div class="freshness-stat"><strong>${value}</strong><span>${label}</span></div>`)
    .join("");

  document.getElementById("active-list").innerHTML = (data.activeFighters || [])
    .map(
      (row) => `
        <div class="active-row">
          <div class="row-main">
            <strong>${row.fighter_name}</strong>
            <span>${row.primary_weight_class} - ${row.rank_status} - debut: ${dateOnly(row.first_espn_fight_date || row.first_fight_date)} - last fight: ${dateOnly(row.last_fight_date)} - ${row.activity_source || "warehouse"}</span>
          </div>
          <span class="row-value">${Number(row.current_relevance_score || 0).toFixed(2)}</span>
        </div>
      `,
    )
    .join("");
}

function renderEspnCurrentCard() {
  const espn = data.espn || { summary: {}, fights: [] };
  const summary = espn.summary || {};
  document.getElementById("espn-event-title").textContent = summary.nextEvent || "Run ESPN update to load card";
  document.getElementById("espn-event-date").textContent = summary.nextEventDate || "No ESPN snapshot yet";
  const chips = [
    ["Events", summary.events || 0],
    ["Fights", summary.fights || 0],
    ["Athletes", summary.competitors || 0],
    ["Years", summary.yearRange || (summary.years || []).join("-") || "ESPN"],
  ];
  document.getElementById("espn-summary").innerHTML = chips
    .map(([label, value]) => `<div class="espn-chip"><strong>${value}</strong><span>${label}</span></div>`)
    .join("");

  document.getElementById("espn-fight-card").innerHTML = (espn.fights || [])
    .map(
      (fight) => `
        <div class="fight-card-row">
          <div>
            <strong>${fight.matchup || "TBD"}</strong>
            <span>${fight.weight_class || "Open"} - ${fight.status || "Scheduled"} - ${fight.broadcast || "TBA"}</span>
          </div>
          <span class="row-value">${fight.country || ""}</span>
        </div>
      `,
    )
    .join("");

  const maxFights = Math.max(1, ...(espn.coverage || []).map((row) => Number(row.fights || 0)));
  document.getElementById("espn-coverage").innerHTML = (espn.coverage || [])
    .map((row) => {
      const width = (Number(row.fights || 0) / maxFights) * 100;
      return `
        <div class="coverage-row">
          <strong>${row.event_year}</strong>
          <div class="coverage-track"><div class="coverage-fill" style="width:${width}%"></div></div>
          <span>${row.events} events / ${row.fights} fights</span>
        </div>
      `;
    })
    .join("");
}

function fighterOptionLabel(profile) {
  const division = profile.latest_weight_class || "Open";
  const record = profile.latest_record || `${profile.record_wins}-${profile.record_losses}-${profile.record_draws}`;
  return `${profile.fighter_name} (${division}, ${record})`;
}

function renderFighterSelects() {
  const profiles = data.fighterProfiles || [];
  const options = profiles
    .map((profile, index) => `<option value="${index}">${fighterOptionLabel(profile)}</option>`)
    .join("");
  const selectA = document.getElementById("fighter-a-select");
  const selectB = document.getElementById("fighter-b-select");
  if (!selectA || !selectB) return;
  selectA.innerHTML = options;
  selectB.innerHTML = options;

  const islamIndex = profiles.findIndex((profile) => profile.fighter_name === "Islam Makhachev");
  const topuriaIndex = profiles.findIndex((profile) => profile.fighter_name === "Ilia Topuria");
  selectA.value = String(islamIndex >= 0 ? islamIndex : 0);
  selectB.value = String(topuriaIndex >= 0 ? topuriaIndex : Math.min(1, profiles.length - 1));
  selectA.addEventListener("change", updateFighterComparison);
  selectB.addEventListener("change", updateFighterComparison);
}

function renderFighterCard(profile, side) {
  if (!profile) return "";
  const record = profile.latest_record || `${profile.record_wins}-${profile.record_losses}-${profile.record_draws}`;
  return `
    <div class="fighter-photo">
      ${profile.photo_url ? `<img src="${profile.photo_url}" alt="${profile.fighter_name}" loading="lazy" onerror="this.remove()" />` : ""}
      <span>${initials(profile.fighter_name)}</span>
    </div>
    <div class="fighter-card-body">
      <p class="eyebrow">Title Card ${side}</p>
      <h3>${profile.fighter_name}</h3>
      <p>${profile.latest_weight_class || "Open"} - ${profile.country || "Unknown"} - ${record}</p>
      <div class="style-pill">${profile.fight_style || "Activity Profile"}<span>${profile.style_source || "estimated"}</span></div>
      <div class="profile-stats">
        <div><span>UFC/ESPN wins</span><strong>${profile.espn_wins}/${profile.espn_fights}</strong></div>
        <div><span>Win rate</span><strong>${formatPercent(profile.win_rate || 0)}</strong></div>
        <div><span>Sig strikes/fight</span><strong>${Number(profile.avg_sig_strikes_landed || 0).toFixed(1)}</strong></div>
        <div><span>TD landed/fight</span><strong>${Number(profile.avg_takedowns_landed || 0).toFixed(2)}</strong></div>
        <div><span>Avg control</span><strong>${Number(profile.avg_control_minutes || 0).toFixed(2)} min</strong></div>
        <div><span>Grappling pressure</span><strong>${formatPercent(profile.grappling_score || 0)}</strong></div>
        <div><span>Recency</span><strong>${formatPercent(profile.recency_rate || 0)}</strong></div>
        <div><span>Tracked debut</span><strong>${profile.first_fight_date || "N/A"}</strong></div>
      </div>
    </div>
  `;
}

function matchupProbability(profileA, profileB) {
  const diff = Number(profileA.matchup_score || 0) - Number(profileB.matchup_score || 0);
  const raw = 1 / (1 + Math.exp(-5 * diff));
  return Math.max(0.08, Math.min(0.92, raw));
}

function metricComparisonRow(label, aValue, bValue, max = 100) {
  return `
    <div class="matchup-metric-row">
      <span>${label}</span>
      <div class="dual-bar">
        <div class="dual-bar-a" style="width:${barWidth(aValue, max)}"></div>
        <div class="dual-bar-b" style="width:${barWidth(bValue, max)}"></div>
      </div>
      <strong>${Number(aValue || 0).toFixed(1)} / ${Number(bValue || 0).toFixed(1)}</strong>
    </div>
  `;
}

function explainMatchup(profileA, profileB, probabilityA) {
  const signals = [
    ["striking volume", Number(profileA.avg_sig_strikes_landed || 0), Number(profileB.avg_sig_strikes_landed || 0), "sig strikes/fight"],
    ["grappling pressure", Number(profileA.grappling_score || 0), Number(profileB.grappling_score || 0), "grappling score"],
    ["control time", Number(profileA.avg_control_minutes || 0), Number(profileB.avg_control_minutes || 0), "control min/fight"],
    ["takedown output", Number(profileA.avg_takedowns_landed || 0), Number(profileB.avg_takedowns_landed || 0), "TD/fight"],
    ["recency", Number(profileA.recency_rate || 0), Number(profileB.recency_rate || 0), "recency"],
  ];
  const leader = probabilityA >= 0.5 ? profileA : profileB;
  const trailing = probabilityA >= 0.5 ? profileB : profileA;
  const leaderSide = probabilityA >= 0.5 ? "A" : "B";
  const usefulSignals = signals
    .map(([label, a, b, unit]) => {
      const leaderValue = leaderSide === "A" ? a : b;
      const otherValue = leaderSide === "A" ? b : a;
      return { label, unit, delta: leaderValue - otherValue, leaderValue, otherValue };
    })
    .filter((row) => row.delta > 0.4)
    .sort((a, b) => b.delta - a.delta)
    .slice(0, 3);

  const bullets = usefulSignals.length
    ? usefulSignals.map((row) => `<li>${leader.fighter_name} leads in ${row.label}: ${row.leaderValue.toFixed(1)} vs ${row.otherValue.toFixed(1)} ${row.unit}.</li>`).join("")
    : `<li>The matchup is close; neither fighter has a dominant statistical edge in the current feature set.</li>`;

  return `
    <strong>Why the model leans ${leader.fighter_name}</strong>
    <p>${leader.fighter_name} profiles as ${leader.fight_style || "an activity-based profile"} while ${trailing.fighter_name} profiles as ${trailing.fight_style || "an activity-based profile"}.</p>
    <ul>${bullets}</ul>
  `;
}

function updateFighterComparison() {
  const profiles = data.fighterProfiles || [];
  const selectA = document.getElementById("fighter-a-select");
  const selectB = document.getElementById("fighter-b-select");
  if (!profiles.length || !selectA || !selectB) return;

  let indexA = Number(selectA.value || 0);
  let indexB = Number(selectB.value || 1);
  if (indexA === indexB && profiles.length > 1) {
    indexB = indexA === 0 ? 1 : 0;
    selectB.value = String(indexB);
  }

  const profileA = profiles[indexA];
  const profileB = profiles[indexB];
  const probabilityA = matchupProbability(profileA, profileB);
  const probabilityB = 1 - probabilityA;

  document.getElementById("fighter-a-card").innerHTML = renderFighterCard(profileA, "A");
  document.getElementById("fighter-b-card").innerHTML = renderFighterCard(profileB, "B");
  document.getElementById("matchup-probability").textContent =
    `${Math.round(probabilityA * 100)}% / ${Math.round(probabilityB * 100)}%`;
  document.getElementById("matchup-meter-a").style.width = `${probabilityA * 100}%`;
  document.getElementById("model-explainability").innerHTML = explainMatchup(profileA, profileB, probabilityA);
  document.getElementById("matchup-summary").innerHTML = `
    <strong>${profileA.fighter_name}</strong> vs <strong>${profileB.fighter_name}</strong>
    ${metricComparisonRow("Win rate", profileA.win_rate, profileB.win_rate)}
    ${metricComparisonRow("Recency", profileA.recency_rate, profileB.recency_rate)}
    ${metricComparisonRow("Sig strikes/fight", profileA.avg_sig_strikes_landed, profileB.avg_sig_strikes_landed, 100)}
    ${metricComparisonRow("TD landed/fight", profileA.avg_takedowns_landed, profileB.avg_takedowns_landed, 6)}
    ${metricComparisonRow("Control min/fight", profileA.avg_control_minutes, profileB.avg_control_minutes, 6)}
    ${metricComparisonRow("Grappling pressure", profileA.grappling_score, profileB.grappling_score)}
    ${metricComparisonRow("Experience", Number(profileA.experience_score || 0) * 100, Number(profileB.experience_score || 0) * 100)}
    ${metricComparisonRow("Model score", Number(profileA.matchup_score || 0) * 100, Number(profileB.matchup_score || 0) * 100)}
  `;
}

function svgText(x, y, text, anchor = "middle", size = 10, color = "#646464") {
  return `<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" fill="${color}" font-weight="700">${text}</text>`;
}

function renderFighterRadar() {
  const fighter = data.topFighters[0];
  const svg = document.getElementById("fighter-radar");
  if (!fighter) {
    svg.innerHTML = "";
    return;
  }
  const metrics = isEspnAnalytics() && isActivityFighterMode()
    ? [
        ["Win", Number(fighter.win_rate) / 100],
        ["Recency", Number(fighter.finish_rate) / 100],
        ["Activity", Math.min(Number(fighter.fights) / 35, 1)],
        ["Score", Math.min(Number(fighter.dominance_score), 1)],
        ["Exp", Math.min(Number(fighter.fights) / 40, 1)],
      ]
    : [
        ["Win", Number(fighter.win_rate) / 100],
        ["Finish", Number(fighter.finish_rate) / 100],
        ["Volume", Math.min(Number(fighter.sig_strikes_per_minute) / 8, 1)],
        ["Score", Math.min(Number(fighter.dominance_score), 1)],
        ["Exp", Math.min(Number(fighter.fights) / 5, 1)],
      ];
  const cx = 180;
  const cy = 145;
  const radius = 105;
  const points = metrics.map(([, value], index) => {
    const angle = -Math.PI / 2 + (index / metrics.length) * Math.PI * 2;
    return [cx + Math.cos(angle) * radius * value, cy + Math.sin(angle) * radius * value];
  });
  const grid = [0.33, 0.66, 1]
    .map((scale) => {
      const ring = metrics
        .map(([,], index) => {
          const angle = -Math.PI / 2 + (index / metrics.length) * Math.PI * 2;
          return `${cx + Math.cos(angle) * radius * scale},${cy + Math.sin(angle) * radius * scale}`;
        })
        .join(" ");
      return `<polygon points="${ring}" fill="none" stroke="#dedede" stroke-width="1" />`;
    })
    .join("");
  const axes = metrics
    .map(([label], index) => {
      const angle = -Math.PI / 2 + (index / metrics.length) * Math.PI * 2;
      const x = cx + Math.cos(angle) * (radius + 22);
      const y = cy + Math.sin(angle) * (radius + 22);
      return `<line x1="${cx}" y1="${cy}" x2="${cx + Math.cos(angle) * radius}" y2="${cy + Math.sin(angle) * radius}" stroke="#e8e8e8" />${svgText(x, y, label)}`;
    })
    .join("");
  svg.innerHTML = `
    ${grid}
    ${axes}
    <polygon points="${points.map((point) => point.join(",")).join(" ")}" fill="rgba(196,22,42,.22)" stroke="#c4162a" stroke-width="3" />
    ${svgText(cx, 288, fighter.fighter_name, "middle", 14, "#111111")}
  `;
}

function renderFighterScatter() {
  const svg = document.getElementById("fighter-scatter");
  const rows = data.topFighters || [];
  const w = 420;
  const h = 320;
  const pad = 46;
  const points = rows
    .map((row) => {
      const x = pad + (Number(row.win_rate) / 100) * (w - pad * 2);
      const y = h - pad - (Number(row.finish_rate) / 100) * (h - pad * 2);
      const r = Math.min(18, 6 + Number(row.fights || 1) * 0.45);
      return `<circle cx="${x}" cy="${y}" r="${r}" fill="#c4162a" opacity=".78" stroke="#fff" stroke-width="1.5"><title>${row.fighter_name}</title></circle>`;
    })
    .join("");
  svg.innerHTML = `
    <line x1="${pad}" y1="${h - pad}" x2="${w - pad}" y2="${h - pad}" stroke="#d8d8d8" />
    <line x1="${pad}" y1="${pad}" x2="${pad}" y2="${h - pad}" stroke="#d8d8d8" />
    ${svgText(w / 2, h - 10, "Win Rate", "middle", 12)}
    ${svgText(18, h / 2, isActivityFighterMode() ? "Recency" : "Finish", "middle", 12)}
    ${points}
  `;
}

function renderMethodHeatmap() {
  const methods = topStatusGroups(data.fights, isEspnAnalytics() ? 4 : 3);
  const grouped = groupBy(data.fights, "weight_class");
  const template = `104px repeat(${methods.length}, minmax(42px, 1fr))`;
  const rows = Object.entries(grouped)
    .map(([weight, fights]) => {
      const cells = methods
        .map((method) => {
          const count = fights.filter((fight) => fight.method_group === method).length;
          const rate = fights.length ? count / fights.length : 0;
          const color = `rgba(196,22,42,${0.25 + rate * 0.75})`;
          return `<div class="heatmap-cell" style="background:${color}">${Math.round(rate * 100)}%</div>`;
        })
        .join("");
      return `<div class="heatmap-row" style="grid-template-columns:${template}"><div class="heatmap-label">${weight || "Unknown"}</div>${cells}</div>`;
    })
    .join("");
  document.getElementById("method-heatmap").innerHTML = `
    <div class="heatmap-row" style="grid-template-columns:${template}"><div></div>${methods.map((m) => `<div class="heatmap-label">${m}</div>`).join("")}</div>
    ${rows}
  `;
}

function renderDeepMethodHeatmap() {
  const rows = data.deepMethodByDivision || [];
  const methods = ["KO/TKO", "Submission", "Decision", "Other"].filter((method) =>
    rows.some((row) => row.method_group === method),
  );
  const grouped = groupBy(rows, "weight_class");
  const template = `126px repeat(${methods.length}, minmax(0, 1fr))`;
  const heatmapRows = Object.entries(grouped)
    .sort(([, aRows], [, bRows]) => {
      const aTotal = Math.max(...aRows.map((row) => Number(row.division_fights || 0)));
      const bTotal = Math.max(...bRows.map((row) => Number(row.division_fights || 0)));
      return bTotal - aTotal;
    })
    .map(([division, divisionRows]) => {
      const cells = methods
        .map((method) => {
          const match = divisionRows.find((row) => row.method_group === method);
          const rate = Number(match?.method_rate || 0);
          const fights = Number(match?.fights || 0);
          const color = `rgba(196,22,42,${0.2 + (rate / 100) * 0.8})`;
          return `<div class="heatmap-cell" style="background:${color}" title="${division}: ${fights} ${method} fights">${formatPercent(rate)}</div>`;
        })
        .join("");
      return `<div class="heatmap-row" style="grid-template-columns:${template}"><div class="heatmap-label">${division}</div>${cells}</div>`;
    })
    .join("");

  document.getElementById("deep-method-heatmap").innerHTML = `
    <div class="heatmap-row" style="grid-template-columns:${template}"><div></div>${methods.map((method) => `<div class="heatmap-label">${method}</div>`).join("")}</div>
    ${heatmapRows}
  `;
}

function renderDeepMethodLeaders() {
  const rows = (data.deepMethodMix || []).sort((a, b) => Number(b.fights || 0) - Number(a.fights || 0));
  const total = rows.reduce((sum, row) => sum + Number(row.fights || 0), 0) || 1;
  document.getElementById("deep-method-leaders").innerHTML = rows
    .map((row) => {
      const pct = (Number(row.fights || 0) / total) * 100;
      const color = methodColors[row.method_group] || methodColors.Other;
      return `
        <div class="method-leader-row">
          <div class="bar-meta">
            <span><i style="background:${color}"></i>${row.method_group}</span>
            <strong>${row.fights} fights - ${formatPercent(pct)}</strong>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    })
    .join("");
}

function renderOutcomeFlow() {
  const svg = document.getElementById("outcome-flow");
  const methods = Object.entries(groupBy(data.fights, "method_group"))
    .map(([name, rows]) => ({ name, count: rows.length }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 4);
  const total = data.fights.length || 1;
  const leftX = 28;
  const rightX = 300;
  const baseY = 54;
  const gap = 68;
  const flows = methods
    .map((method, index) => {
      const y = baseY + index * gap;
      const width = 7 + (method.count / total) * 34;
      return `
        <path d="M ${leftX + 106} ${y} C 170 ${y}, 215 ${150}, ${rightX} ${150}" fill="none" stroke="#c4162a" stroke-width="${width}" opacity=".36" />
        <rect x="${leftX}" y="${y - 18}" width="104" height="36" rx="6" fill="#111" />
        ${svgText(leftX + 52, y + 5, method.name, "middle", 11, "#fff")}
      `;
    })
    .join("");
  svg.innerHTML = `
    ${flows}
    <rect x="${rightX}" y="120" width="108" height="60" rx="7" fill="#c4162a" />
    ${svgText(rightX + 54, 154, isEspnAnalytics() ? "Statuses" : "Outcomes", "middle", 13, "#fff")}
    ${svgText(220, 292, `${total} fights modeled`, "middle", 12, "#646464")}
  `;
}

function renderFilteredKpis(fights) {
  const completed = fights.filter((fight) => fight.is_completed || fight.method_group === "Final").length;
  const scheduled = fights.filter((fight) => fight.is_scheduled || fight.method_group === "Scheduled").length;
  const eventCount = uniqueCount(fights, isEspnAnalytics() ? "event_id" : "event_name") || uniqueCount(fights, "event_name");
  const values = isEspnAnalytics()
    ? [
        ["Fights", fights.length],
        ["Completed", completed],
        ["Scheduled", scheduled],
        ["Events w/ Fights", eventCount],
        ["Fights/Event", (fights.length / Math.max(1, eventCount)).toFixed(1)],
      ]
    : [
        ["Fights", fights.length],
        ["Finish Rate", formatPercent(fights.length ? (sumBool(fights, "is_finish") / fights.length) * 100 : 0)],
        ["KO Rate", formatPercent(fights.length ? (sumBool(fights, "is_ko") / fights.length) * 100 : 0)],
        ["Sub Rate", formatPercent(fights.length ? (sumBool(fights, "is_submission") / fights.length) * 100 : 0)],
        ["Avg Minutes", average(fights, "fight_minutes").toFixed(1)],
      ];
  document.getElementById("filtered-kpis").innerHTML = values
    .map(([label, value]) => `<article class="filtered-kpi-card"><strong>${value}</strong><span>${label}</span></article>`)
    .join("");
}

function renderMethodMix(fights = data.fights) {
  const grouped = Object.entries(groupBy(fights, "method_group"))
    .map(([method_group, rows]) => ({ method_group, fights: rows.length }))
    .sort((a, b) => b.fights - a.fights);
  const total = grouped.reduce((sum, row) => sum + row.fights, 0) || 1;
  let cursor = 0;
  const segments = grouped.map((row) => {
    const start = cursor;
    const end = cursor + (row.fights / total) * 360;
    cursor = end;
    const color = methodColors[row.method_group] || methodColors.Other;
    return `${color} ${start}deg ${end}deg`;
  });

  document.getElementById("method-donut").style.background = `conic-gradient(${segments.join(", ")})`;
  document.getElementById("method-legend").innerHTML = grouped
    .map((row) => {
      const color = methodColors[row.method_group] || methodColors.Other;
      const pct = ((row.fights / total) * 100).toFixed(1);
      return `
        <div class="legend-row">
          <span class="legend-swatch" style="background:${color}"></span>
          <div class="row-main"><strong>${row.method_group}</strong><span>${row.fights} fights</span></div>
          <span class="row-value">${pct}%</span>
        </div>
      `;
    })
    .join("");
}

function renderYearBars(fights = data.fights) {
  const grouped = Object.entries(groupBy(fights, "event_year"))
    .map(([event_year, rows]) => ({
      event_year,
      fights: rows.length,
      completed: rows.filter((fight) => fight.is_completed || fight.method_group === "Final").length,
      scheduled: rows.filter((fight) => fight.is_scheduled || fight.method_group === "Scheduled").length,
      finish_rate: rows.length ? (sumBool(rows, "is_finish") / rows.length) * 100 : 0,
    }))
    .sort((a, b) => Number(a.event_year) - Number(b.event_year));
  const maxFights = Math.max(1, ...grouped.map((row) => row.fights));
  document.getElementById("year-bars").innerHTML = grouped
    .map((row) => {
      const height = Math.max(16, (row.fights / maxFights) * 190);
      const completionRate = row.fights ? row.completed / row.fights : 0;
      const opacity = isEspnAnalytics() ? Math.max(0.42, completionRate) : Math.max(0.42, row.finish_rate / 100);
      const title = isEspnAnalytics()
        ? `${row.event_year}: ${row.fights} fights, ${row.completed} final, ${row.scheduled} scheduled`
        : `${row.event_year}: ${row.fights} fights, ${formatPercent(row.finish_rate)} finish rate`;
      return `<div class="spark-bar" style="height:${height}px;opacity:${opacity}" title="${title}"><span>${String(row.event_year).slice(2)}</span></div>`;
    })
    .join("");
}

function renderFighterRanking() {
  document.getElementById("fighter-ranking").innerHTML = data.topFighters
    .map(
      (row, index) => `
        <div class="rank-row">
          <span class="rank-badge">${index + 1}</span>
          <div class="row-main">
            <strong>${row.fighter_name}</strong>
            <span>${row.country} - ${row.wins}-${row.fights - row.wins} - ${formatPercent(row.win_rate)} win rate</span>
          </div>
          <span class="row-value">${row.dominance_score}</span>
        </div>
      `,
    )
    .join("");
}

function renderWeightBars(fights = data.fights) {
  const grouped = Object.entries(groupBy(fights, "weight_class"))
    .map(([weight_class, rows]) => ({
      weight_class: weight_class || "Unknown",
      finish_rate: rows.length ? (sumBool(rows, "is_finish") / rows.length) * 100 : 0,
      fights: rows.length,
    }))
    .sort((a, b) => b.fights - a.fights || b.finish_rate - a.finish_rate);
  const maxFights = Math.max(1, ...grouped.map((row) => row.fights));

  document.getElementById("weight-bars").innerHTML = grouped
    .map(
      (row) => {
        const width = isEspnAnalytics() ? (row.fights / maxFights) * 100 : row.finish_rate;
        const metric = isEspnAnalytics() ? `${row.fights} fights` : formatPercent(row.finish_rate);
        return `
        <div class="bar-row">
          <div class="bar-meta">
            <span>${row.weight_class}</span>
            <span>${metric}</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${width}%"></div>
          </div>
        </div>
      `;
      },
    )
    .join("");
}

function renderEvents(fights = data.fights) {
  const grouped = Object.entries(groupBy(fights, isEspnAnalytics() ? "event_id" : "event_name"))
    .map(([, rows]) => ({
      event_name: rows[0]?.event_name || "Unknown Event",
      event_date: isEspnAnalytics() ? dateOnly(rows[0]?.event_date) : rows[0]?.event_year || "",
      fights: rows.length,
      finishes: sumBool(rows, "is_finish"),
      completed: rows.filter((fight) => fight.is_completed || fight.method_group === "Final").length,
      scheduled: rows.filter((fight) => fight.is_scheduled || fight.method_group === "Scheduled").length,
    }))
    .sort((a, b) => (isEspnAnalytics() ? b.fights - a.fights : b.finishes - a.finishes || b.fights - a.fights))
    .slice(0, 6);
  document.getElementById("event-list").innerHTML = grouped
    .map(
      (row) => {
        const value = isEspnAnalytics() ? `${row.completed}/${row.scheduled}` : row.finishes;
        const subtitle = isEspnAnalytics()
          ? `${row.event_date} - ${row.fights} fights - final/scheduled`
          : `${row.event_date} - ${row.fights} fights`;
        return `
        <div class="event-row">
          <div class="row-main">
            <strong>${row.event_name}</strong>
            <span>${subtitle}</span>
          </div>
          <span class="row-value">${value}</span>
        </div>
      `;
      },
    )
    .join("");
}

function renderCountries() {
  document.getElementById("country-list").innerHTML = data.countries
    .map(
      (row) => `
        <div class="country-row">
          <div class="row-main">
            <strong>${row.country}</strong>
            <span>${row.fighters} fighters - ${row.wins} wins</span>
          </div>
          <span class="row-value">${row.title_wins} title</span>
        </div>
      `,
    )
    .join("");
}

renderKpis();
renderCurrentLayer();
renderEspnCurrentCard();
renderFighterSelects();
updateFighterComparison();
renderFilterControls();
renderFighterRanking();
renderCountries();
renderFighterRadar();
renderFighterScatter();
renderMethodHeatmap();
renderDeepMethodHeatmap();
renderDeepMethodLeaders();
renderOutcomeFlow();

function updateFilteredDashboard() {
  const fights = filteredFights();
  renderFilteredKpis(fights);
  renderMethodMix(fights);
  renderYearBars(fights);
  renderWeightBars(fights);
  renderEvents(fights);
}

updateFilteredDashboard();
