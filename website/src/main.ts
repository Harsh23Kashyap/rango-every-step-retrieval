import "@fontsource-variable/martian-mono";
import "@fontsource-variable/literata";
import "./base.css";
import "./site.css";
import { loadData, projectName, type Case, type Outcome, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";
import { forestPlot, heroMini, lengthChart, projectChart, table2Chart, toolsChart } from "./charts";
import { Sheet, caseName, matches, type Filter } from "./sheet";

const PREFS_KEY = "rango-every-step-prefs";
type Theme = "system" | "light" | "dark";
interface Prefs { theme: Theme; outcome: Filter["outcome"]; project: string }
const DEFAULTS: Prefs = { theme: "system", outcome: "all", project: "all" };

const $ = <T extends HTMLElement = HTMLElement>(sel: string): T => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#main");

const OUTCOME_CHIPS: [Filter["outcome"], string][] = [
  ["all", "All outcomes"],
  ["every", "Every-step only"],
  ["first", "First-step-only wins"],
  ["both", "Both runs"],
  ["neither", "Neither run"],
  ["short", "One-sentence wins"],
];

let prefs: Prefs = sanitize(readPrefs<Prefs>(PREFS_KEY, DEFAULTS));

function sanitize(p: Prefs): Prefs {
  const themes: Theme[] = ["system", "light", "dark"];
  return {
    theme: themes.includes(p.theme) ? p.theme : "system",
    outcome: OUTCOME_CHIPS.some(([v]) => v === p.outcome) ? p.outcome : "all",
    project: typeof p.project === "string" ? p.project : "all",
  };
}

function applyTheme(): void {
  const dark = prefs.theme === "dark" || (prefs.theme === "system" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  const btn = $<HTMLButtonElement>("#theme");
  btn.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", dark ? "#17130f" : "#fcfaf8");
}

$("#theme").addEventListener("click", () => {
  const nowDark = document.documentElement.dataset.theme === "dark";
  prefs = { ...prefs, theme: nowDark ? "light" : "dark" };
  writePrefs(PREFS_KEY, prefs);
  applyTheme();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (prefs.theme === "system") applyTheme(); });
applyTheme();

const count = (n: number | undefined, word: string): string => `${n} ${word}${n === 1 ? "" : "s"}`;

function runLine(label: string, r: Case["every"]): string {
  return r.proved ? `${label}: proved in ${r.seconds} s, ${count(r.sentences, "sentence")}` : `${label}: no proof within 600 s`;
}

function runText(r: Case["every"]): string {
  return r.proved ? `Proved in ${r.seconds} s: ${count(r.sentences, "sentence")}, ${count(r.tactics, "tactic")} by the authors' count` : "No proof within 600 s";
}

function renderCase(data: StudyData, c: Case): void {
  const body = $("#case-body");
  const name = projectName(data, c.project);
  const head = document.createElement("p");
  head.className = "case__id";
  head.innerHTML = `<span class="case__project"></span> <code class="case__path"></code> <span class="case__line"></span>`;
  head.querySelector(".case__project")!.textContent = name;
  head.querySelector(".case__path")!.textContent = c.path;
  head.querySelector(".case__line")!.textContent = `line ${c.line}`;
  const dl = document.createElement("dl");
  dl.className = "case__runs";
  const rows: [string, string, string][] = [
    ["every", "Every-step Rango", runText(c.every)],
    ["first", "First-step-only", runText(c.first)],
    ["plain", "Human proof", count(c.human_tactics, "tactic")],
    ["plain", "Paper's ablations", `without lemma retrieval ${c.no_lemmas ? "proved" : "not proved"}; without proof retrieval ${c.no_proofs ? "proved" : "not proved"}`],
  ];
  if (c.cell === "one-step") rows.push(["plain", "Winning proof", "One sentence, written from the first proof state, where both runs retrieve the same proofs"]);
  if (c.cell === "multi-step") rows.push(["plain", "Winning proof", "Two or more sentences, so the two runs' proof queries can differ after the first step"]);
  for (const [kind, k, v] of rows) {
    const wrap = document.createElement("div");
    wrap.className = `case__row case__row--${kind}${kind !== "plain" && !(kind === "every" ? c.every : c.first).proved ? " is-none" : ""}`;
    const dt = document.createElement("dt");
    dt.textContent = k;
    const dd = document.createElement("dd");
    dd.textContent = v;
    wrap.append(dt, dd);
    dl.append(wrap);
  }
  const note = document.createElement("p");
  note.className = "provenance";
  note.textContent = `From the released files rango.json, rango-abl-first-step.json, rango-abl-no-lemmas.json, rango-abl-no-proofs.json and human.json. Tactic counts use the authors' rule; sentences are counted with comments removed, leaving out the Proof and Qed lines, as in the amendment. Record ${c.id}.`;
  body.replaceChildren(head, dl, note);
}

function renderSaved(data: StudyData): void {
  const c = data.cases.find((x) => x.id === data.saved_case)!;
  const host = $("#saved-case");
  const label = document.createElement("p");
  label.className = "saved__label";
  label.textContent = "Saved case";
  const text = document.createElement("p");
  text.className = "saved__text";
  text.textContent = `${caseName(c, projectName(data, c.project))}. ${runLine("Every-step", c.every)}; ${runLine("first-step-only", c.first)}.`;
  const open = document.createElement("a");
  open.className = "link";
  open.href = "#case";
  open.textContent = "Open this theorem in the sheet";
  open.addEventListener("click", () => select(c.id, false));
  host.replaceChildren(label, text, open);
}

let state: { data: StudyData; selected: string; hero: Sheet; sheet: Sheet; play: Playback } | null = null;

function select(id: string, focus: boolean): void {
  if (!state) return;
  const c = state.data.cases.find((x) => x.id === id);
  if (!c) return;
  state.selected = id;
  $<HTMLButtonElement>("#export").disabled = false;
  if (!matches(c, { outcome: prefs.outcome, project: prefs.project })) {
    prefs = { ...prefs, outcome: "all", project: "all" };
    writePrefs(PREFS_KEY, prefs);
    applyFilter();
  }
  state.hero.select(id, false);
  state.sheet.select(id, focus);
  renderCase(state.data, c);
  markTally(c.project);
}

function filterLabel(v: Filter["outcome"]): string {
  return OUTCOME_CHIPS.find(([k]) => k === v)![1];
}

function applyFilter(): void {
  if (!state) return;
  const f: Filter = { outcome: prefs.outcome, project: prefs.project };
  const shown = state.sheet.apply(f, filterLabel(f.outcome));
  $("#shown-count").textContent = `${shown} of 500 theorems shown`;
  document.querySelectorAll<HTMLButtonElement>("#outcome-chips [role=radio]").forEach((b) => {
    const on = b.dataset.value === f.outcome;
    b.setAttribute("aria-checked", on ? "true" : "false");
    b.tabIndex = on ? 0 : -1;
  });
  $<HTMLSelectElement>("#project-select").value = f.project;
  const current = state.data.cases.find((c) => c.id === state!.selected);
  if (!current || !matches(current, f)) {
    const first = state.data.cases.find((c) => matches(c, f));
    if (first) select(first.id, false);
    else {
      state.selected = "";
      state.hero.select("", false);
      state.sheet.select("", false);
      $("#case-body").textContent = "No theorem matches these filters. Choose All outcomes or another project to inspect a case.";
      $<HTMLButtonElement>("#export").disabled = true;
      $("#export-status").textContent = "";
      markTally("");
    }
  }
}

function buildFilters(data: StudyData): void {
  const chips = $("#outcome-chips");
  chips.replaceChildren();
  for (const [v, label] of OUTCOME_CHIPS) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip";
    b.setAttribute("role", "radio");
    b.dataset.value = v;
    if (v !== "all") {
      const glyph = v === "short" ? 'data-o="every" data-cell="one-step"' : `data-o="${v}"`;
      b.innerHTML = `<span class="key cell" ${glyph} aria-hidden="true"><span class="cell__l"></span><span class="cell__r"></span></span>`;
    }
    b.append(label);
    b.addEventListener("click", () => { prefs = { ...prefs, outcome: v }; writePrefs(PREFS_KEY, prefs); applyFilter(); });
    b.addEventListener("keydown", (e) => {
      const i = OUTCOME_CHIPS.findIndex(([k]) => k === v);
      const d = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      const next = OUTCOME_CHIPS[(i + d + OUTCOME_CHIPS.length) % OUTCOME_CHIPS.length][0];
      prefs = { ...prefs, outcome: next };
      writePrefs(PREFS_KEY, prefs);
      applyFilter();
      chips.querySelector<HTMLButtonElement>(`[data-value="${next}"]`)?.focus();
    });
    chips.append(b);
  }
  const sel = $<HTMLSelectElement>("#project-select");
  sel.replaceChildren(new Option("All projects", "all"), ...data.projects.map((p) => new Option(p.name, p.project)));
  if (prefs.project !== "all" && !data.projects.some((p) => p.project === prefs.project)) prefs = { ...prefs, project: "all" };
  sel.onchange = () => { prefs = { ...prefs, project: sel.value }; writePrefs(PREFS_KEY, prefs); applyFilter(); };
}

function buildTally(data: StudyData): void {
  const tbody = $("#tally-table").querySelector("tbody")!;
  tbody.replaceChildren(...data.projects.map((p) => {
    const tr = document.createElement("tr");
    tr.dataset.project = p.project;
    const th = document.createElement("th");
    th.scope = "row";
    th.textContent = p.name;
    tr.append(th, ...[p.every, p.first, p.n].map((v) => { const td = document.createElement("td"); td.textContent = String(v); return td; }));
    return tr;
  }));
  const tfoot = $("#tally-table").querySelector("tfoot")!;
  tfoot.innerHTML = "<tr><th scope=\"row\">All 12 projects</th><td>150</td><td>111</td><td>500</td></tr>";
}

function markTally(project: string): void {
  document.querySelectorAll<HTMLTableRowElement>("#tally-table tbody tr").forEach((tr) => tr.classList.toggle("is-current", tr.dataset.project === project));
}

let replayAt = -1;

function replayStep(data: StudyData, i: number, final: boolean): void {
  replayAt = final ? -1 : i;
  document.querySelectorAll<HTMLTableRowElement>("#tally-table tbody tr").forEach((tr, n) => {
    tr.hidden = !final && n > i;
    tr.classList.toggle("is-lit", !final && n === i);
  });
  $("#tally-table").querySelector("tfoot")!.hidden = !final;
  state?.sheet.highlight(final ? null : data.projects[i].project);
  state?.hero.highlight(final ? null : data.projects[i].project);
  if (!final) $("#playstate").textContent = `Project ${i + 1} of 12: ${data.projects[i].name}`;
}

function buildClaims(data: StudyData): void {
  $("#claims-list").replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    li.id = `claim-${c.id}`;
    const strong = document.createElement("strong");
    strong.textContent = `${c.id}, ${c.label}. `;
    li.append(strong, document.createTextNode(c.text));
    return li;
  }));
}

const CASE_CLAIMS = ["C1", "C2", "C3", "C20", "C22"];
const SCORING = "proved when a proof is present and its time is under 600 s";

function casePayload(data: StudyData, c: Case): { name: string; payload: object } {
  const f: Filter = { outcome: prefs.outcome, project: prefs.project };
  const shown = data.cases.filter((x) => matches(x, f)).map((x) => x.id);
  const tally = data.projects.find((p) => p.project === c.project)!;
  return { name: `rango-every-step-case-${c.id}.json`, payload: { kind: "rango-every-step-case-file", selected: c, filter: f, shown_ids: shown, project_tally: tally,
    source: data.source, scoring: SCORING, sentences: "comments removed; the Proof and Qed lines not counted (AMENDMENT-1.md)" } };
}

function exportCase(): void {
  if (!state) return;
  const { data, selected } = state;
  const c = data.cases.find((x) => x.id === selected);
  if (!c) return;
  const { name, payload } = casePayload(data, c);
  try {
    downloadJson(name, payload, data, CASE_CLAIMS);
    $("#export-status").textContent = `Case file saved as ${name}. tools/check_export.py checks it against this page's data.`;
  } catch {
    $("#export-status").textContent = "The browser refused the download. Allow downloads for this page and try again.";
  }
}

// the close's panel: the provenance fields every case file carries, shown for the saved theorem
function renderFileFields(data: StudyData): void {
  const c = data.cases.find((x) => x.id === data.saved_case)!;
  const rows: [string, string][] = [
    ["kind", "rango-every-step-case-file"],
    ["package_version", data.package_version],
    ["data_sha256", data.data_sha256],
    ["claim_ids", CASE_CLAIMS.join(", ")],
    ["selected", `${c.id}, ${projectName(data, c.project)} ${c.path}, line ${c.line}`],
    ["scoring", SCORING],
  ];
  $("#file-fields").replaceChildren(...rows.map(([k, v]) => {
    const d = document.createElement("div");
    const dt = document.createElement("dt");
    dt.textContent = k;
    const dd = document.createElement("dd");
    dd.textContent = v;
    d.append(dt, dd);
    return d;
  }));
}

// hand the main thread back between render chunks, so no single task blocks input for long
const yieldToMain = (): Promise<void> => new Promise((r) => setTimeout(r, 0));

async function render(data: StudyData): Promise<void> {
  const onSelect = (id: string, from: "pointer" | "keyboard"): void => {
    select(id, from === "keyboard");
    // stacked layout: the case panel sits under the sheet, so a tap brings it into view
    if (from === "pointer" && matchMedia("(max-width: 1023px)").matches) $("#case").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
  };
  const hero = new Sheet({ data, host: $("#hero-sheet"), interactive: false, onSelect: (id) => { select(id, false); $("#case").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" }); } });
  renderSaved(data);
  heroMini($("#hero-mini"), data);
  await yieldToMain();
  const sheet = new Sheet({ data, host: $("#app-sheet"), interactive: true, onSelect });
  await yieldToMain();
  toolsChart($("#tools-chart"), data);
  lengthChart($("#length-chart"), data, (id) => {
    select(id, false);
    const heading = $("#case-h");
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    $("#case").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
  });
  projectChart($("#project-chart"), data);
  table2Chart($("#table2-chart"), data);
  forestPlot($("#forest"), data);
  await yieldToMain();
  buildTally(data);
  buildClaims(data);
  renderFileFields(data);
  $("#data-hash").textContent = `Data file sha256 ${data.data_sha256.slice(0, 16)}, package ${data.package_version}`;

  const pauseBtn = $<HTMLButtonElement>("#pause");
  const play = new Playback(data.projects.length, 700, (i) => replayStep(data, i, false), (s) => {
    pauseBtn.disabled = s !== "playing";
    if (s === "done") { replayStep(data, 0, true); $("#playstate").textContent = "Replay finished: showing the full tally"; }
    const at = replayAt >= 0 ? `project ${replayAt + 1} of 12, ${data.projects[replayAt].name}` : "";
    if (s === "paused") $("#playstate").textContent = at ? `Paused at ${at}. Replay starts again; Start over shows the full tally.` : "Showing the full tally";
    if (s === "playing") $("#playstate").textContent = `Playing: ${at}`;
  });
  state = { data, selected: data.saved_case, hero, sheet, play };
  buildFilters(data);
  applyFilter();
  select(state.selected, false);
}

$("#play").addEventListener("click", () => {
  if (!state) return;
  if (reducedMotion.matches) { replayStep(state.data, 0, true); $("#playstate").textContent = "Reduced motion: showing the full tally at once"; return; }
  state.play.reset();
  state.play.play();
});
reducedMotion.addEventListener("change", () => {
  if (!state || !reducedMotion.matches) return;
  state.play.pause();
  replayStep(state.data, 0, true);
  $("#playstate").textContent = "Reduced motion: showing the full tally at once";
});
$("#pause").addEventListener("click", () => state?.play.pause());
$("#reset").addEventListener("click", () => {
  if (!state) return;
  state.play.pause();
  replayStep(state.data, 0, true);
  $("#playstate").textContent = "Showing the full tally";
});
$("#export").addEventListener("click", exportCase);

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    await render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    errorBox.hidden = false;
    document.querySelectorAll(".chart-state").forEach((p) => { p.textContent = "Not loaded: see the message at the top of the page."; });
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

// tasteskill's moment loader, served as a plain file from public/assets (not bundled)
import(/* @vite-ignore */ new URL("assets/moments/moments.js", document.baseURI).href).catch(() => document.documentElement.classList.add("mo-safe"));

export type { Outcome };
