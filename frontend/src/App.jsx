import React, { useEffect, useMemo, useState } from "react";

const allValue = "__all__";

const methodColors = {
  "KO/TKO": "#d2162f",
  Submission: "#f2f2f2",
  Decision: "#8e8e8e",
  Final: "#d2162f",
  Scheduled: "#f2f2f2",
  "In Progress": "#8f1020",
  Postponed: "#8e8e8e",
  Canceled: "#cfcfcf",
  Other: "#cfcfcf",
};

const formatNumber = new Intl.NumberFormat("en-US");
const formatPercent = (value, digits = 1) => `${Number(value || 0).toFixed(digits)}%`;
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
const dateOnly = (value) => (value ? String(value).slice(0, 10) : "unknown");
const barWidth = (value, max = 100) => `${clamp((Number(value || 0) / max) * 100, 0, 100)}%`;

function groupBy(rows, key) {
  return rows.reduce((acc, row) => {
    const value = row[key] ?? "Unknown";
    acc[value] = acc[value] || [];
    acc[value].push(row);
    return acc;
  }, {});
}

function sumBool(rows, key) {
  return rows.reduce((sum, row) => sum + (row[key] ? 1 : 0), 0);
}

function average(rows, key) {
  if (!rows.length) return 0;
  return rows.reduce((sum, row) => sum + Number(row[key] || 0), 0) / rows.length;
}

function uniqueCount(rows, key) {
  return new Set(rows.map((row) => row[key]).filter(Boolean)).size;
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

function isEspnAnalytics(data) {
  return data.analyticsMode === "espn_schedule";
}

function isActivityFighterMode(data) {
  return ["espn_activity", "featured_active"].includes(data.topFightersMode);
}

function topStatusGroups(rows, limit = 4) {
  return Object.entries(groupBy(rows, "method_group"))
    .map(([name, groupRows]) => ({ name, count: groupRows.length }))
    .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name))
    .slice(0, limit)
    .map((row) => row.name);
}

function fighterOptionLabel(profile) {
  const division = profile.latest_weight_class || "Open";
  const record = profile.latest_record || `${profile.record_wins}-${profile.record_losses}-${profile.record_draws}`;
  return `${profile.fighter_name} (${division}, ${record})`;
}

function matchupProbability(profileA, profileB) {
  const diff = Number(profileA.matchup_score || 0) - Number(profileB.matchup_score || 0);
  const raw = 1 / (1 + Math.exp(-5 * diff));
  return clamp(raw, 0.08, 0.92);
}

const apiBaseUrl = (import.meta.env.VITE_MMA_API_URL || "").replace(/\/$/, "");
const apiUrl = (path) => `${apiBaseUrl}${path}`;

async function fetchJsonWithTimeout(url, timeoutMs = 3000) {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(url, { signal: controller.signal });
    if (!response.ok) {
      throw new Error(`${url} returned ${response.status}`);
    }
    return await response.json();
  } finally {
    window.clearTimeout(timer);
  }
}

async function loadProjectData() {
  try {
    const apiData = await fetchJsonWithTimeout(apiUrl("/api/project-data"), 2500);
    return { ...apiData, runtimeSource: "custom_api" };
  } catch (apiError) {
    const staticUrl = `${import.meta.env.BASE_URL}data.json`;
    const staticData = await fetchJsonWithTimeout(staticUrl, 7000);
    return {
      ...staticData,
      runtimeSource: "static_json",
      apiFallbackReason: apiError.message,
    };
  }
}

function metricComparisonRows(profileA, profileB) {
  return [
    ["Win rate", profileA.win_rate, profileB.win_rate, 100],
    ["Recency", profileA.recency_rate, profileB.recency_rate, 100],
    ["Sig strikes/fight", profileA.avg_sig_strikes_landed, profileB.avg_sig_strikes_landed, 100],
    ["TD landed/fight", profileA.avg_takedowns_landed, profileB.avg_takedowns_landed, 6],
    ["Control min/fight", profileA.avg_control_minutes, profileB.avg_control_minutes, 6],
    ["Grappling pressure", profileA.grappling_score, profileB.grappling_score, 100],
    ["Experience", Number(profileA.experience_score || 0) * 100, Number(profileB.experience_score || 0) * 100, 100],
    ["Model score", Number(profileA.matchup_score || 0) * 100, Number(profileB.matchup_score || 0) * 100, 100],
  ];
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

  return { leader, trailing, usefulSignals };
}

function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    loadProjectData()
      .then((payload) => {
        if (mounted) {
          setData(payload);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message);
        }
      });
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    if (!data || data.runtimeSource !== "custom_api" || typeof EventSource === "undefined") {
      return undefined;
    }

    const events = new EventSource(apiUrl("/api/live"));
    events.addEventListener("project-data", () => {
      loadProjectData()
        .then(setData)
        .catch((err) => setError(err.message));
    });
    return () => events.close();
  }, [data?.runtimeSource]);

  if (error) return <BootScreen title="Data load error" body={error} />;
  if (!data) return <BootScreen title="Loading fight intelligence" body="Connecting to the custom API, then falling back to the static data mart if needed." />;

  return <Dashboard data={data} />;
}

function BootScreen({ title, body }) {
  return (
    <main className="boot-screen">
      <div className="octagon-loader" />
      <p className="eyebrow">MMA Analytics</p>
      <h1>{title}</h1>
      <p>{body}</p>
    </main>
  );
}

function Dashboard({ data }) {
  const [filters, setFilters] = useState({
    year: allValue,
    weightClass: allValue,
    methodGroup: allValue,
    country: allValue,
  });

  const filteredFights = useMemo(() => {
    return (data.fights || []).filter((fight) => {
      const yearMatch = filters.year === allValue || String(fight.event_year) === String(filters.year);
      const weightMatch = filters.weightClass === allValue || fight.weight_class === filters.weightClass;
      const methodMatch = filters.methodGroup === allValue || fight.method_group === filters.methodGroup;
      const countryMatch = filters.country === allValue || fight.event_country === filters.country;
      return yearMatch && weightMatch && methodMatch && countryMatch;
    });
  }, [data.fights, filters]);

  return (
    <div className="app-shell">
      <Topbar />
      <main>
        <HeroSection data={data} />
        <CurrentLayer data={data} />
        <FighterComparison data={data} />
        <EspnSection data={data} />
        <InteractiveAnalytics data={data} filters={filters} setFilters={setFilters} fights={filteredFights} />
        <DeepStatsSection data={data} />
        <BusinessSection />
        <ArchitectureSection />
        <InsightsSection data={data} fights={filteredFights} />
        <MethodologySection data={data} />
        <ModelSection />
        <PowerBiSection />
      </main>
      <footer className="footer">
        <span>MMA Analytics Dashboard</span>
        <span>React - Python - SQL - DuckDB - Power BI - Machine Learning</span>
      </footer>
    </div>
  );
}

function Topbar() {
  return (
    <header className="topbar">
      <a className="brand" href="#overview" aria-label="MMA Analytics home">
        <span className="brand-mark">MMA</span>
        <span>Analytics Command Center</span>
      </a>
      <nav className="nav" aria-label="Page sections">
        <a href="#freshness">Freshness</a>
        <a href="#compare">Compare</a>
        <a href="#analytics">Analytics</a>
        <a href="#deep-stats">Deep Stats</a>
        <a href="#methodology">Methodology</a>
        <a href="#powerbi">Power BI</a>
      </nav>
    </header>
  );
}

function HeroSection({ data }) {
  const summary = data.summary || {};
  const espnSummary = data.espn?.summary || {};
  const sourceLabel = data.runtimeSource === "custom_api"
    ? "Custom MMA Analytics API + DuckDB/public data mart"
    : isEspnAnalytics(data)
    ? "ESPN historical/current layer + DuckDB warehouse"
    : data.generatedFrom;
  const kpis = [
    ["Delivery Mode", data.runtimeSource === "custom_api" ? "Custom API" : "Static JSON"],
    ["Live Updates", data.runtimeSource === "custom_api" ? "SSE enabled" : "Fallback"],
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

  return (
    <section id="overview" className="hero section">
      <div className="hero-arena" aria-hidden="true">
        <div className="octagon-outline" />
        <div className="cage-lines" />
      </div>
      <div className="hero-copy">
        <p className="eyebrow">UFC Analytics Portfolio Project</p>
        <h1>UFC Historical Performance Analysis</h1>
        <p className="lead">
          React command center for MMA fight analytics: ESPN freshness, DuckDB warehouse metrics,
          fighter comparison, division finish patterns and BI-ready storytelling.
        </p>
        <div className="actions">
          <a className="button primary" href="../README.md">Project Docs</a>
          <a className="button" href="../sql/02_advanced_analytics.sql">SQL Models</a>
        </div>
      </div>
      <aside className="scoreboard" aria-label="Project KPI summary">
        <div className="scoreboard-header">
          <span>Portfolio Dataset</span>
          <strong>{sourceLabel}</strong>
        </div>
        <div className="kpi-grid">
          {kpis.map(([label, value]) => (
            <article className="kpi-card" key={label}>
              <strong>{typeof value === "number" ? formatNumber.format(value) : value}</strong>
              <span>{label}</span>
            </article>
          ))}
        </div>
      </aside>
    </section>
  );
}

function SectionHeading({ eyebrow, title, lead, compact = false }) {
  return (
    <div className={`section-heading ${compact ? "compact" : ""}`}>
      <p className="eyebrow">{eyebrow}</p>
      <h2>{title}</h2>
      {lead ? <p className="lead">{lead}</p> : null}
    </div>
  );
}

function CurrentLayer({ data }) {
  const summary = data.summary || {};
  const freshnessValues = [
    ["Latest Completed", summary.latestEventDate || "Unknown"],
    ["Days Since", summary.daysSinceLatestEvent ?? "N/A"],
    ["Freshness", summary.freshnessStatus || "unknown"],
    ["Coverage Through", summary.coverageThroughDate || "N/A"],
  ];

  return (
    <section id="freshness" className="section current-section" aria-label="Current roster and data freshness">
      <div className="current-grid">
        <article className="freshness-card">
          <p className="eyebrow">Current Data Layer</p>
          <h2>Active fighters and data freshness</h2>
          <div className="freshness-stats">
            {freshnessValues.map(([label, value]) => (
              <div className="freshness-stat" key={label}>
                <strong>{value}</strong>
                <span>{label}</span>
              </div>
            ))}
          </div>
        </article>
        <article className="panel">
          <div className="panel-title">
            <span>Active Fighter Watchlist</span>
            <small>Individual tracked debut + recent form</small>
          </div>
          <div className="active-list">
            {(data.activeFighters || []).map((row) => (
              <div className="active-row" key={row.fighter_name}>
                <div className="row-main">
                  <strong>{row.fighter_name}</strong>
                  <span>
                    {row.primary_weight_class} - {row.rank_status} - debut:{" "}
                    {dateOnly(row.first_espn_fight_date || row.first_fight_date)} - last fight:{" "}
                    {dateOnly(row.last_fight_date)} - {row.activity_source || "warehouse"}
                  </span>
                </div>
                <span className="row-value">{Number(row.current_relevance_score || 0).toFixed(2)}</span>
              </div>
            ))}
          </div>
        </article>
      </div>
    </section>
  );
}

function FighterComparison({ data }) {
  const profiles = data.fighterProfiles || [];
  const defaultA = Math.max(0, profiles.findIndex((profile) => profile.fighter_name === "Islam Makhachev"));
  const defaultBIndex = profiles.findIndex((profile) => profile.fighter_name === "Ilia Topuria");
  const defaultB = defaultBIndex >= 0 ? defaultBIndex : Math.min(1, profiles.length - 1);
  const [fighterA, setFighterA] = useState(defaultA);
  const [fighterB, setFighterB] = useState(defaultB);

  useEffect(() => {
    if (!profiles.length) return;
    setFighterA(defaultA);
    setFighterB(defaultB);
  }, [profiles.length]);

  if (!profiles.length) return null;

  const indexA = clamp(fighterA, 0, profiles.length - 1);
  let indexB = clamp(fighterB, 0, profiles.length - 1);
  if (indexA === indexB && profiles.length > 1) {
    indexB = indexA === 0 ? 1 : 0;
  }

  const profileA = profiles[indexA];
  const profileB = profiles[indexB];
  const probabilityA = matchupProbability(profileA, profileB);
  const probabilityB = 1 - probabilityA;
  const explanation = explainMatchup(profileA, profileB, probabilityA);

  return (
    <section id="compare" className="section compare-section" aria-label="Fighter comparison lab">
      <SectionHeading
        eyebrow="Active Fighter Comparison"
        title="Compare two active fighters"
        lead="A curated pool of roughly 50 active, ranked or high-visibility fighters. The model blends ESPN activity, record, win rate, recency, experience and style indicators."
      />
      <div className="comparison-controls">
        <label>
          <span>Fighter A</span>
          <select value={indexA} onChange={(event) => setFighterA(Number(event.target.value))}>
            {profiles.map((profile, index) => (
              <option value={index} key={profile.fighter_name}>
                {fighterOptionLabel(profile)}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Fighter B</span>
          <select value={indexB} onChange={(event) => setFighterB(Number(event.target.value))}>
            {profiles.map((profile, index) => (
              <option value={index} key={profile.fighter_name}>
                {fighterOptionLabel(profile)}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="comparison-grid">
        <FighterCard profile={profileA} side="A" />
        <article className="probability-card">
          <span className="probability-label">Estimated win probability</span>
          <strong>{Math.round(probabilityA * 100)}% / {Math.round(probabilityB * 100)}%</strong>
          <div className="matchup-meter">
            <div style={{ width: `${probabilityA * 100}%` }} />
          </div>
          <div className="model-explainability">
            <strong>Why the model leans {explanation.leader.fighter_name}</strong>
            <p>
              {explanation.leader.fighter_name} profiles as {explanation.leader.fight_style || "an activity-based fighter"} while{" "}
              {explanation.trailing.fighter_name} profiles as {explanation.trailing.fight_style || "an activity-based fighter"}.
            </p>
            <ul>
              {explanation.usefulSignals.length ? (
                explanation.usefulSignals.map((row) => (
                  <li key={row.label}>
                    Leads in {row.label}: {row.leaderValue.toFixed(1)} vs {row.otherValue.toFixed(1)} {row.unit}.
                  </li>
                ))
              ) : (
                <li>The matchup is close; neither fighter has a dominant statistical edge in the current feature set.</li>
              )}
            </ul>
          </div>
          <div className="matchup-summary">
            <strong>{profileA.fighter_name}</strong> vs <strong>{profileB.fighter_name}</strong>
            {metricComparisonRows(profileA, profileB).map(([label, aValue, bValue, max]) => (
              <MetricComparisonRow key={label} label={label} aValue={aValue} bValue={bValue} max={max} />
            ))}
          </div>
        </article>
        <FighterCard profile={profileB} side="B" />
      </div>
    </section>
  );
}

function FighterCard({ profile, side }) {
  const record = profile.latest_record || `${profile.record_wins}-${profile.record_losses}-${profile.record_draws}`;
  return (
    <article className="fighter-card">
      <div className="fighter-photo">
        {profile.photo_url ? <img src={profile.photo_url} alt={profile.fighter_name} loading="lazy" /> : null}
        <span>{initials(profile.fighter_name)}</span>
      </div>
      <div className="fighter-card-body">
        <p className="eyebrow">Title Card {side}</p>
        <h3>{profile.fighter_name}</h3>
        <p>{profile.latest_weight_class || "Open"} - {profile.country || "Unknown"} - {record}</p>
        <div className="style-pill">
          {profile.fight_style || "Activity Profile"}
          <span>{profile.style_source || "estimated"}</span>
        </div>
        <div className="profile-stats">
          <div><span>UFC/ESPN wins</span><strong>{profile.espn_wins}/{profile.espn_fights}</strong></div>
          <div><span>Win rate</span><strong>{formatPercent(profile.win_rate || 0)}</strong></div>
          <div><span>Sig strikes/fight</span><strong>{Number(profile.avg_sig_strikes_landed || 0).toFixed(1)}</strong></div>
          <div><span>TD landed/fight</span><strong>{Number(profile.avg_takedowns_landed || 0).toFixed(2)}</strong></div>
          <div><span>Avg control</span><strong>{Number(profile.avg_control_minutes || 0).toFixed(2)} min</strong></div>
          <div><span>Grappling pressure</span><strong>{formatPercent(profile.grappling_score || 0)}</strong></div>
          <div><span>Recency</span><strong>{formatPercent(profile.recency_rate || 0)}</strong></div>
          <div><span>Tracked debut</span><strong>{profile.first_fight_date || "N/A"}</strong></div>
        </div>
      </div>
    </article>
  );
}

function MetricComparisonRow({ label, aValue, bValue, max }) {
  return (
    <div className="matchup-metric-row">
      <span>{label}</span>
      <div className="dual-bar">
        <div className="dual-bar-a" style={{ width: barWidth(aValue, max) }} />
        <div className="dual-bar-b" style={{ width: barWidth(bValue, max) }} />
      </div>
      <strong>{Number(aValue || 0).toFixed(1)} / {Number(bValue || 0).toFixed(1)}</strong>
    </div>
  );
}

function EspnSection({ data }) {
  const espn = data.espn || { summary: {}, fights: [] };
  const summary = espn.summary || {};
  const chips = [
    ["Events", summary.events || 0],
    ["Fights", summary.fights || 0],
    ["Athletes", summary.competitors || 0],
    ["Years", summary.yearRange || (summary.years || []).join("-") || "ESPN"],
  ];
  const maxFights = Math.max(1, ...(espn.coverage || []).map((row) => Number(row.fights || 0)));

  return (
    <section id="espn" className="section espn-section" aria-label="ESPN UFC current card">
      <SectionHeading
        eyebrow="ESPN UFC Current Feed"
        title="Historical coverage plus upcoming card context"
      />
      <div className="espn-grid">
        <article className="espn-card-main">
          <div className="panel-title">
            <span>{summary.nextEvent || "Run ESPN update to load card"}</span>
            <small>{summary.nextEventDate || "No ESPN snapshot yet"}</small>
          </div>
          <div className="espn-summary">
            {chips.map(([label, value]) => (
              <div className="espn-chip" key={label}>
                <strong>{typeof value === "number" ? formatNumber.format(value) : value}</strong>
                <span>{label}</span>
              </div>
            ))}
          </div>
          <div className="coverage-bars">
            {(espn.coverage || []).map((row) => (
              <div className="coverage-row" key={row.event_year}>
                <strong>{row.event_year}</strong>
                <div className="coverage-track">
                  <div className="coverage-fill" style={{ width: `${(Number(row.fights || 0) / maxFights) * 100}%` }} />
                </div>
                <span>{row.events} events / {row.fights} fights</span>
              </div>
            ))}
          </div>
        </article>
        <article className="panel">
          <div className="panel-title">
            <span>Fight Card</span>
            <small>Next scheduled event from ESPN scoreboard</small>
          </div>
          <div className="fight-card-list">
            {(espn.fights || []).map((fight, index) => (
              <div className="fight-card-row" key={`${fight.matchup}-${index}`}>
                <div>
                  <strong>{fight.matchup || "TBD"}</strong>
                  <span>{fight.weight_class || "Open"} - {fight.status || "Scheduled"} - {fight.broadcast || "TBA"}</span>
                </div>
                <span className="row-value">{fight.country || ""}</span>
              </div>
            ))}
          </div>
        </article>
      </div>
    </section>
  );
}

function InteractiveAnalytics({ data, filters, setFilters, fights }) {
  const filtersData = data.filters || {};
  return (
    <section id="analytics" className="section filters-section" aria-label="Interactive dashboard filters">
      <SectionHeading eyebrow="Interactive Mini Dashboard" title="Filter the analytics view" compact />
      <div className="filter-panel">
        <FilterSelect label="Year" value={filters.year} values={filtersData.years || []} allLabel="All Years" onChange={(value) => setFilters((current) => ({ ...current, year: value }))} />
        <FilterSelect label="Weight Class" value={filters.weightClass} values={filtersData.weightClasses || []} allLabel="All Weight Classes" onChange={(value) => setFilters((current) => ({ ...current, weightClass: value }))} />
        <FilterSelect label="Status / Result" value={filters.methodGroup} values={filtersData.methodGroups || []} allLabel="All Statuses" onChange={(value) => setFilters((current) => ({ ...current, methodGroup: value }))} />
        <FilterSelect label="Event Country" value={filters.country} values={filtersData.countries || []} allLabel="All Countries" onChange={(value) => setFilters((current) => ({ ...current, country: value }))} />
      </div>
      <FilteredKpis data={data} fights={fights} />
      <div className="dashboard-strip">
        <MethodMix data={data} fights={fights} />
        <YearBars data={data} fights={fights} />
      </div>
      <div className="analytics-grid">
        <FighterRanking data={data} />
        <WeightBars data={data} fights={fights} />
        <EventLeaders data={data} fights={fights} />
        <CountrySignals data={data} />
      </div>
    </section>
  );
}

function FilterSelect({ label, value, values, allLabel, onChange }) {
  return (
    <label>
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value={allValue}>{allLabel}</option>
        {values.map((option) => (
          <option value={option} key={option}>{option}</option>
        ))}
      </select>
    </label>
  );
}

function FilteredKpis({ data, fights }) {
  const completed = fights.filter((fight) => fight.is_completed || fight.method_group === "Final").length;
  const scheduled = fights.filter((fight) => fight.is_scheduled || fight.method_group === "Scheduled").length;
  const eventCount = uniqueCount(fights, isEspnAnalytics(data) ? "event_id" : "event_name") || uniqueCount(fights, "event_name");
  const values = isEspnAnalytics(data)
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

  return (
    <div className="filtered-kpis">
      {values.map(([label, value]) => (
        <article className="filtered-kpi-card" key={label}>
          <strong>{typeof value === "number" ? formatNumber.format(value) : value}</strong>
          <span>{label}</span>
        </article>
      ))}
    </div>
  );
}

function MethodMix({ data, fights }) {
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

  return (
    <article className="panel wide">
      <div className="panel-title">
        <span>{isEspnAnalytics(data) ? "Status Mix" : "Method Mix"}</span>
        <small>{isEspnAnalytics(data) ? "Final vs scheduled share" : "KO/TKO, submission and decision share"}</small>
      </div>
      <div className="method-layout">
        <div className="donut" style={{ background: `conic-gradient(${segments.join(", ")})` }} aria-label="Method mix donut chart" />
        <div className="legend">
          {grouped.map((row) => {
            const pct = (row.fights / total) * 100;
            const color = methodColors[row.method_group] || methodColors.Other;
            return (
              <div className="legend-row" key={row.method_group}>
                <span className="legend-swatch" style={{ background: color }} />
                <div className="row-main">
                  <strong>{row.method_group}</strong>
                  <span>{formatNumber.format(row.fights)} fights</span>
                </div>
                <span className="row-value">{pct.toFixed(1)}%</span>
              </div>
            );
          })}
        </div>
      </div>
    </article>
  );
}

function YearBars({ data, fights }) {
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

  return (
    <article className="panel">
      <div className="panel-title">
        <span>Fight Trend</span>
        <small>Volume by selected year range</small>
      </div>
      <div className="spark-bars">
        {grouped.map((row) => {
          const height = Math.max(16, (row.fights / maxFights) * 190);
          const completionRate = row.fights ? row.completed / row.fights : 0;
          const opacity = isEspnAnalytics(data) ? Math.max(0.42, completionRate) : Math.max(0.42, row.finish_rate / 100);
          const title = isEspnAnalytics(data)
            ? `${row.event_year}: ${row.fights} fights, ${row.completed} final, ${row.scheduled} scheduled`
            : `${row.event_year}: ${row.fights} fights, ${formatPercent(row.finish_rate)} finish rate`;
          return (
            <div className="spark-bar" style={{ height, opacity }} title={title} key={row.event_year}>
              <span>{String(row.event_year).slice(2)}</span>
            </div>
          );
        })}
      </div>
    </article>
  );
}

function FighterRanking({ data }) {
  return (
    <article className="panel">
      <div className="panel-title">
        <span>Top Activity Score</span>
        <small>ESPN current-form ranking</small>
      </div>
      <div className="ranking">
        {(data.topFighters || []).map((row, index) => (
          <div className="rank-row" key={row.fighter_name}>
            <span className="rank-badge">{index + 1}</span>
            <div className="row-main">
              <strong>{row.fighter_name}</strong>
              <span>{row.country} - {row.wins}-{row.fights - row.wins} - {formatPercent(row.win_rate)} win rate</span>
            </div>
            <span className="row-value">{row.dominance_score}</span>
          </div>
        ))}
      </div>
    </article>
  );
}

function WeightBars({ data, fights }) {
  const grouped = Object.entries(groupBy(fights, "weight_class"))
    .map(([weight_class, rows]) => ({
      weight_class: weight_class || "Unknown",
      finish_rate: rows.length ? (sumBool(rows, "is_finish") / rows.length) * 100 : 0,
      fights: rows.length,
    }))
    .sort((a, b) => b.fights - a.fights || b.finish_rate - a.finish_rate);
  const maxFights = Math.max(1, ...grouped.map((row) => row.fights));

  return (
    <article className="panel">
      <div className="panel-title">
        <span>Weight Class Coverage</span>
        <small>Volume or finish rates by division</small>
      </div>
      <div className="bar-list">
        {grouped.map((row) => {
          const width = isEspnAnalytics(data) ? (row.fights / maxFights) * 100 : row.finish_rate;
          const metric = isEspnAnalytics(data) ? `${formatNumber.format(row.fights)} fights` : formatPercent(row.finish_rate);
          return (
            <div className="bar-row" key={row.weight_class}>
              <div className="bar-meta">
                <span>{row.weight_class}</span>
                <span>{metric}</span>
              </div>
              <div className="bar-track">
                <div className="bar-fill" style={{ width: `${width}%` }} />
              </div>
            </div>
          );
        })}
      </div>
    </article>
  );
}

function EventLeaders({ data, fights }) {
  const grouped = Object.entries(groupBy(fights, isEspnAnalytics(data) ? "event_id" : "event_name"))
    .map(([, rows]) => ({
      event_name: rows[0]?.event_name || "Unknown Event",
      event_date: isEspnAnalytics(data) ? dateOnly(rows[0]?.event_date) : rows[0]?.event_year || "",
      fights: rows.length,
      finishes: sumBool(rows, "is_finish"),
      completed: rows.filter((fight) => fight.is_completed || fight.method_group === "Final").length,
      scheduled: rows.filter((fight) => fight.is_scheduled || fight.method_group === "Scheduled").length,
    }))
    .sort((a, b) => (isEspnAnalytics(data) ? b.fights - a.fights : b.finishes - a.finishes || b.fights - a.fights))
    .slice(0, 7);

  return (
    <article className="panel">
      <div className="panel-title">
        <span>Event Leaders</span>
        <small>Filtered events by selected layer</small>
      </div>
      <div className="event-list">
        {grouped.map((row) => {
          const value = isEspnAnalytics(data) ? `${row.completed}/${row.scheduled}` : row.finishes;
          const subtitle = isEspnAnalytics(data)
            ? `${row.event_date} - ${row.fights} fights - final/scheduled`
            : `${row.event_date} - ${row.fights} fights`;
          return (
            <div className="event-row" key={`${row.event_name}-${row.event_date}`}>
              <div className="row-main">
                <strong>{row.event_name}</strong>
                <span>{subtitle}</span>
              </div>
              <span className="row-value">{value}</span>
            </div>
          );
        })}
      </div>
    </article>
  );
}

function CountrySignals({ data }) {
  return (
    <article className="panel">
      <div className="panel-title">
        <span>Country Signals</span>
        <small>Wins and title wins</small>
      </div>
      <div className="country-list">
        {(data.countries || []).map((row) => (
          <div className="country-row" key={row.country}>
            <div className="row-main">
              <strong>{row.country}</strong>
              <span>{row.fighters} fighters - {row.wins} wins</span>
            </div>
            <span className="row-value">{row.title_wins} title</span>
          </div>
        ))}
      </div>
    </article>
  );
}

function DeepStatsSection({ data }) {
  return (
    <section id="deep-stats" className="section deep-method-section" aria-label="Deep method of victory analytics">
      <SectionHeading
        eyebrow="Deep Stats Layer"
        title="How fights finish by division"
        lead="KO/TKO, submission and decision analysis comes from the warehouse fight-stat layer, because ESPN scoreboard coverage does not expose method-of-victory detail."
      />
      <div className="deep-method-grid">
        <article className="panel wide">
          <div className="panel-title">
            <span>Method Heatmap by Division</span>
            <small>KO/TKO vs submission vs decision</small>
          </div>
          <DeepMethodHeatmap rows={data.deepMethodByDivision || []} />
        </article>
        <article className="panel">
          <div className="panel-title">
            <span>Deep Method Mix</span>
            <small>Warehouse outcome detail</small>
          </div>
          <DeepMethodLeaders rows={data.deepMethodMix || []} />
        </article>
      </div>
    </section>
  );
}

function DeepMethodHeatmap({ rows }) {
  const methods = ["KO/TKO", "Submission", "Decision", "Other"].filter((method) =>
    rows.some((row) => row.method_group === method),
  );
  const grouped = Object.entries(groupBy(rows, "weight_class")).sort(([, aRows], [, bRows]) => {
    const aTotal = Math.max(...aRows.map((row) => Number(row.division_fights || 0)));
    const bTotal = Math.max(...bRows.map((row) => Number(row.division_fights || 0)));
    return bTotal - aTotal;
  });

  return (
    <div className="heatmap deep-heatmap" style={{ "--heatmap-cols": `150px repeat(${methods.length}, minmax(78px, 1fr))` }}>
      <div className="heatmap-row">
        <div />
        {methods.map((method) => <div className="heatmap-label" key={method}>{method}</div>)}
      </div>
      {grouped.map(([division, divisionRows]) => (
        <div className="heatmap-row" key={division}>
          <div className="heatmap-label">{division}</div>
          {methods.map((method) => {
            const match = divisionRows.find((row) => row.method_group === method);
            const rate = Number(match?.method_rate || 0);
            const fights = Number(match?.fights || 0);
            return (
              <div
                className="heatmap-cell"
                style={{ background: `rgba(210,22,47,${0.2 + (rate / 100) * 0.8})` }}
                title={`${division}: ${fights} ${method} fights`}
                key={method}
              >
                {formatPercent(rate)}
                <small>{fights} fights</small>
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
}

function DeepMethodLeaders({ rows }) {
  const sortedRows = [...rows].sort((a, b) => Number(b.fights || 0) - Number(a.fights || 0));
  const total = sortedRows.reduce((sum, row) => sum + Number(row.fights || 0), 0) || 1;

  return (
    <div className="method-leader-list">
      {sortedRows.map((row) => {
        const pct = (Number(row.fights || 0) / total) * 100;
        const color = methodColors[row.method_group] || methodColors.Other;
        return (
          <div className="method-leader-row" key={row.method_group}>
            <div className="bar-meta">
              <span><i style={{ background: color }} />{row.method_group}</span>
              <strong>{row.fights} fights - {formatPercent(pct)}</strong>
            </div>
            <div className="bar-track">
              <div className="bar-fill" style={{ width: `${pct}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}

function BusinessSection() {
  return (
    <section id="business" className="section two-column">
      <div>
        <p className="eyebrow">Business Problem</p>
        <h2>What decisions can a sports organization make?</h2>
      </div>
      <div className="text-block">
        <p>
          The dashboard helps executives, matchmakers and performance teams identify dominant fighters,
          action-heavy divisions, event quality, geographic talent pools and historical changes in fight outcomes.
        </p>
        <div className="decision-grid">
          <article><h3>Scouting</h3><p>Compare fighters by win rate, finish profile, activity and title-fight performance.</p></article>
          <article><h3>Event Strategy</h3><p>Prioritize cards and divisions with stronger finish rates and audience-friendly styles.</p></article>
          <article><h3>Market Expansion</h3><p>Analyze countries producing winners, title contenders and event demand signals.</p></article>
        </div>
      </div>
    </section>
  );
}

function ArchitectureSection() {
  return (
    <section id="architecture" className="section">
      <SectionHeading eyebrow="Architecture" title="From raw fights to executive dashboard" />
      <div className="flow">
        <FlowNode number="01" title="Source" body="ESPN UFC scoreboard, historical snapshots and warehouse fight-stat samples." />
        <FlowNode number="02" title="Python ETL" body="Extract, clean, standardize and derive analytics-ready metrics." />
        <FlowNode number="03" title="DuckDB Warehouse" body="Star schema tables, marts and SQL views for analysis." />
        <FlowNode number="04" title="React + Power BI" body="Interactive portfolio app plus BI page blueprint and semantic measures." />
      </div>
    </section>
  );
}

function FlowNode({ number, title, body }) {
  return (
    <div className="flow-node">
      <span>{number}</span>
      <strong>{title}</strong>
      <p>{body}</p>
    </div>
  );
}

function InsightsSection({ data, fights }) {
  return (
    <section id="insights" className="section">
      <SectionHeading eyebrow="Exploratory Analysis" title="Questions answered by the project" />
      <div className="viz-lab">
        <article className="panel">
          <div className="panel-title">
            <span>Fighter Activity Radar</span>
            <small>ESPN recency and results profile</small>
          </div>
          <FighterRadar data={data} />
        </article>
        <article className="panel">
          <div className="panel-title">
            <span>Win vs Recency Scatter</span>
            <small>Fighter activity profiles</small>
          </div>
          <FighterScatter data={data} />
        </article>
        <article className="panel heatmap-panel">
          <div className="panel-title">
            <span>Status Heatmap</span>
            <small>Weight class x final/scheduled</small>
          </div>
          <StatusHeatmap data={data} fights={fights} />
        </article>
        <article className="panel">
          <div className="panel-title">
            <span>Outcome Flow</span>
            <small>Sankey-style summary</small>
          </div>
          <OutcomeFlow data={data} fights={fights} />
        </article>
      </div>
    </section>
  );
}

function SvgText({ x, y, children, anchor = "middle", size = 10, color = "#747474", weight = 800 }) {
  return <text x={x} y={y} textAnchor={anchor} fontSize={size} fill={color} fontWeight={weight}>{children}</text>;
}

function FighterRadar({ data }) {
  const fighter = data.topFighters?.[0];
  if (!fighter) return <svg className="chart-svg" viewBox="0 0 360 310" />;
  const metrics = isEspnAnalytics(data) && isActivityFighterMode(data)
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
  const pointAt = (index, scale) => {
    const angle = -Math.PI / 2 + (index / metrics.length) * Math.PI * 2;
    return [cx + Math.cos(angle) * radius * scale, cy + Math.sin(angle) * radius * scale];
  };
  const shapePoints = metrics.map(([, value], index) => pointAt(index, value).join(",")).join(" ");

  return (
    <svg className="chart-svg" viewBox="0 0 360 310" role="img" aria-label="Fighter radar chart">
      {[0.33, 0.66, 1].map((scale) => (
        <polygon key={scale} points={metrics.map(([,], index) => pointAt(index, scale).join(",")).join(" ")} fill="none" stroke="#dedede" strokeWidth="1" />
      ))}
      {metrics.map(([label], index) => {
        const [x, y] = pointAt(index, 1);
        const [labelX, labelY] = pointAt(index, 1.2);
        return (
          <g key={label}>
            <line x1={cx} y1={cy} x2={x} y2={y} stroke="#e8e8e8" />
            <SvgText x={labelX} y={labelY}>{label}</SvgText>
          </g>
        );
      })}
      <polygon points={shapePoints} fill="rgba(210,22,47,.22)" stroke="#d2162f" strokeWidth="3" />
      <SvgText x={cx} y={292} size={14} color="#f4f4f4">{fighter.fighter_name}</SvgText>
    </svg>
  );
}

function FighterScatter({ data }) {
  const rows = data.topFighters || [];
  const w = 420;
  const h = 320;
  const pad = 46;
  return (
    <svg className="chart-svg" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Fighter scatter plot">
      <line x1={pad} y1={h - pad} x2={w - pad} y2={h - pad} stroke="#d8d8d8" />
      <line x1={pad} y1={pad} x2={pad} y2={h - pad} stroke="#d8d8d8" />
      <SvgText x={w / 2} y={h - 10} size={12}>Win Rate</SvgText>
      <SvgText x={18} y={h / 2} size={12}>{isActivityFighterMode(data) ? "Recency" : "Finish"}</SvgText>
      {rows.map((row) => {
        const x = pad + (Number(row.win_rate) / 100) * (w - pad * 2);
        const y = h - pad - (Number(row.finish_rate) / 100) * (h - pad * 2);
        const r = Math.min(18, 6 + Number(row.fights || 1) * 0.45);
        return (
          <circle key={row.fighter_name} cx={x} cy={y} r={r} fill="#d2162f" opacity=".78" stroke="#fff" strokeWidth="1.5">
            <title>{row.fighter_name}</title>
          </circle>
        );
      })}
    </svg>
  );
}

function StatusHeatmap({ data, fights }) {
  const methods = topStatusGroups(fights, isEspnAnalytics(data) ? 4 : 3);
  const grouped = Object.entries(groupBy(fights, "weight_class")).sort(([, a], [, b]) => b.length - a.length);
  return (
    <div className="heatmap status-heatmap" style={{ "--heatmap-cols": `150px repeat(${methods.length}, minmax(72px, 1fr))` }}>
      <div className="heatmap-row">
        <div />
        {methods.map((method) => <div className="heatmap-label" key={method}>{method}</div>)}
      </div>
      {grouped.map(([weight, rows]) => (
        <div className="heatmap-row" key={weight}>
          <div className="heatmap-label">{weight || "Unknown"}</div>
          {methods.map((method) => {
            const count = rows.filter((fight) => fight.method_group === method).length;
            const rate = rows.length ? count / rows.length : 0;
            return (
              <div className="heatmap-cell" style={{ background: `rgba(210,22,47,${0.2 + rate * 0.8})` }} key={method}>
                {Math.round(rate * 100)}%
                <small>{count}</small>
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
}

function OutcomeFlow({ data, fights }) {
  const methods = Object.entries(groupBy(fights, "method_group"))
    .map(([name, rows]) => ({ name, count: rows.length }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 4);
  const total = fights.length || 1;
  const leftX = 28;
  const rightX = 300;
  const baseY = 54;
  const gap = 68;

  return (
    <svg className="chart-svg" viewBox="0 0 430 320" role="img" aria-label="Outcome flow diagram">
      {methods.map((method, index) => {
        const y = baseY + index * gap;
        const width = 7 + (method.count / total) * 34;
        return (
          <g key={method.name}>
            <path d={`M ${leftX + 106} ${y} C 170 ${y}, 215 150, ${rightX} 150`} fill="none" stroke="#d2162f" strokeWidth={width} opacity=".36" />
            <rect x={leftX} y={y - 18} width="104" height="36" rx="6" fill="#111" />
            <SvgText x={leftX + 52} y={y + 5} size={11} color="#fff">{method.name}</SvgText>
          </g>
        );
      })}
      <rect x={rightX} y="120" width="108" height="60" rx="7" fill="#d2162f" />
      <SvgText x={rightX + 54} y={154} size={13} color="#fff">{isEspnAnalytics(data) ? "Statuses" : "Outcomes"}</SvgText>
      <SvgText x={220} y={292} size={12}>{formatNumber.format(total)} fights modeled</SvgText>
    </svg>
  );
}

function MethodologySection({ data }) {
  const summary = data.summary || {};
  const espnSummary = data.espn?.summary || {};
  return (
    <section id="methodology" className="section methodology-section">
      <SectionHeading
        eyebrow="Data Methodology"
        title="Source trust and modeling boundaries"
        lead="The project separates broad coverage, deep fight statistics and style priors so the dashboard does not pretend every source answers the same question."
      />
      <div className="methodology-grid">
        <article>
          <span>Coverage Layer</span>
          <h3>ESPN UFC Scoreboard</h3>
          <p>Used for event coverage, current cards, fighter activity, recency, records and headshots across the tracked historical feed.</p>
          <strong>{formatNumber.format(espnSummary.fights || summary.fights || 0)} fights - {formatNumber.format(espnSummary.events || summary.events || 0)} events</strong>
        </article>
        <article>
          <span>Deep Stats Layer</span>
          <h3>DuckDB Warehouse</h3>
          <p>Used for methods, significant strikes, takedowns, control time, fight duration and title-fight metrics.</p>
          <strong>{summary.deepStatsFights || 0} demo fights - 20 per division target</strong>
        </article>
        <article>
          <span>Style Layer</span>
          <h3>Curated Active Profiles</h3>
          <p>Used only in the matchup lab to enrich style labels such as grappler, striker, wrestler or hybrid.</p>
          <strong>{(data.fighterProfiles || []).length} featured active fighters</strong>
        </article>
        <article>
          <span>Limitation</span>
          <h3>Method Detail Gap</h3>
          <p>ESPN scoreboard exposes status like Final/Scheduled, but not KO, submission, strikes or control. Those remain in the deep layer.</p>
          <strong>No mixed-source false precision</strong>
        </article>
      </div>
    </section>
  );
}

function ModelSection() {
  return (
    <section id="model" className="section">
      <SectionHeading eyebrow="Data Model" title="Star schema optimized for BI" />
      <div className="model-grid">
        <article className="fact-card"><span>Fact</span><h3>fact_fights</h3><p>One row per UFC fight with outcome flags, duration, strikes, takedowns and title status.</p></article>
        <article><span>Dim</span><h3>dim_fighters</h3><p>Fighter profile, country, stance, height, reach and birth date.</p></article>
        <article><span>Dim</span><h3>dim_events</h3><p>Event name, date, year, month and event type.</p></article>
        <article><span>Dim</span><h3>dim_weight_classes</h3><p>Weight class, gender and official upper limit.</p></article>
        <article><span>Dim</span><h3>dim_methods</h3><p>Method normalization into KO/TKO, submission, decision and other groups.</p></article>
        <article><span>Dim</span><h3>dim_locations</h3><p>Event city, region, country and optional geographic coordinates.</p></article>
      </div>
    </section>
  );
}

function PowerBiSection() {
  const pages = [
    ["01", "Executive Overview", "KPI strip, freshness banner, fight trend, method mix and top dominance table."],
    ["02", "Fighter Analysis", "Fighter slicers, win rate, title success, radar profile, fight history and active watchlist."],
    ["03", "Weight Class Analysis", "Division heatmap, KO/submission mix, action index and year-over-year activity."],
    ["04", "Event Analytics", "Event rankings, finish quality, action score and Sankey-ready outcome flow."],
    ["05", "Geographic Analysis", "Country wins, title wins, location map and market/talent signals."],
    ["06", "Historical Trends", "Moving averages, method mix over time, title fights and UFC evolution."],
  ];
  const assets = [
    ["Theme", "powerbi/theme/mma_analytics_theme.json", "Dark UFC visual system for report pages."],
    ["Power Query", "powerbi/power_query_m/load_processed_csvs.pq", "CSV loader template for the processed data layer."],
    ["DAX", "powerbi/dax_measures.md", "Measures for KPIs, rankings, moving averages and freshness."],
    ["Model", "powerbi/model_relationships.md", "Star-schema relationships and filter direction guidance."],
    ["Build Steps", "powerbi/build_steps_powerbi_desktop.md", "Step-by-step PBIX workflow for Power BI Desktop."],
  ];

  return (
    <section id="powerbi" className="section powerbi-section">
      <SectionHeading
        eyebrow="Power BI Desktop Layer"
        title="PBIX-ready semantic model and report blueprint"
        lead="The repository ships a public-safe Power BI starter kit: theme, Power Query loader, DAX measures, model relationships, QA checklist and six dashboard pages."
      />
      <div className="powerbi-grid">
        <article className="panel powerbi-build-card">
          <div className="panel-title">
            <span>Desktop Build Flow</span>
            <small>Local PBIX, GitHub-safe repo</small>
          </div>
          <ol className="build-steps">
            <li><strong>Prepare data</strong><span>Run scripts/prepare_powerbi_assets.ps1 to regenerate local CSV marts.</span></li>
            <li><strong>Import theme</strong><span>Apply the UFC dark theme from powerbi/theme.</span></li>
            <li><strong>Load model</strong><span>Use the Power Query template or import data/processed CSVs.</span></li>
            <li><strong>Add DAX</strong><span>Create the Measures table and copy the curated KPI measures.</span></li>
            <li><strong>Build pages</strong><span>Follow the six-page dashboard blueprint and QA checklist.</span></li>
          </ol>
        </article>

        <article className="panel powerbi-assets-card">
          <div className="panel-title">
            <span>Included Assets</span>
            <small>Files committed to GitHub</small>
          </div>
          <div className="asset-list">
            {assets.map(([label, path, description]) => (
              <div className="asset-row" key={path}>
                <strong>{label}</strong>
                <code>{path}</code>
                <span>{description}</span>
              </div>
            ))}
          </div>
        </article>
      </div>
      <div className="page-grid powerbi-pages">
        {pages.map(([number, title, body]) => (
          <article key={number}>
            <span>{number}</span>
            <h3>{title}</h3>
            <p>{body}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

export default App;
