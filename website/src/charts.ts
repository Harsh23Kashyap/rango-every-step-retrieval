import type { Case, LengthCell, Outcome, StudyData, ForestRow } from "./data";

const fmt = (n: number): string => n.toLocaleString("en-US");
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
};

function bar(kind: string, share: number, label: string): HTMLElement {
  const b = el("span", `bar bar--${kind}`);
  b.style.setProperty("--w", `${Math.max(0, Math.min(1, share)) * 100}%`);
  if (share === 0) b.classList.add("bar--zero");
  b.title = label;
  return b;
}

// Table II totals: one highlighted series (Rango), two muted rows and the paper's two combined rows (a theorem counts when
// either tool proves it), values printed beside each bar.
export function toolsChart(host: HTMLElement, data: StudyData): void {
  const c16 = data.claims.find((c) => c.id === "C16");
  if (!c16) throw new Error("claim C16 missing");
  const rows: [string, string, string, string][] = [
    ["Rango", "3,325", "32.0%", "every"],
    ["Tactician", "2,575", "24.8%", "muted"],
    ["Proverbot", "2,007", "19.3%", "muted"],
    ["Rango or Tactician", "3,866", "", "outline"],
    ["Rango or Proverbot", "3,724", "", "outline"],
  ];
  const list = el("ul", "bars");
  for (const [name, count, pct, kind] of rows) {
    if (!c16.display_values.includes(count) || (pct && !c16.display_values.includes(pct))) throw new Error(`C16 lacks ${count}`);
    const li = el("li", `bars__row${kind === "outline" ? " bars__row--combined" : ""}`);
    li.append(el("span", "bars__label", name), " ");
    const track = el("span", "bars__track");
    track.append(bar(kind, Number(count.replace(",", "")) / 10396, `${name}: ${count} of 10,396`));
    li.append(track, " ", el("span", "bars__value", pct ? `${count} (${pct})` : count));
    list.append(li);
  }
  host.replaceChildren(list, el("p", "provenance",
    "Bars on one scale from 0 to 10,396 theorems. The last two rows are the paper's combined rows: a theorem counts when either tool proves it, at the shorter of the two times. Claim C16."));
}

function legend(a: [string, string], b: [string, string]): HTMLElement {
  const ul = el("ul", "legend legend--inline");
  for (const [kind, text] of [a, b]) {
    const li = el("li");
    const k = el("span", `swatch swatch--${kind}`);
    k.setAttribute("aria-hidden", "true");
    li.append(k, document.createTextNode(text));
    ul.append(li);
  }
  return ul;
}

// Two series per project on one shared scale (the largest count in the chart), so a project's weight shows.
function pairedBars(host: HTMLElement, rows: { name: string; a: number; b: number; n: number }[], names: [string, string], claim: string): void {
  const max = Math.max(...rows.map((r) => Math.max(r.a, r.b)));
  const list = el("ul", "pairs");
  for (const r of rows) {
    const li = el("li", "pairs__row");
    li.append(el("span", "pairs__label", r.name), " ");
    const track = el("span", "pairs__track");
    track.append(bar("every", r.a / max, `${r.name}, ${names[0]}: ${fmt(r.a)} of ${fmt(r.n)}`), bar("first", r.b / max, `${r.name}, ${names[1]}: ${fmt(r.b)} of ${fmt(r.n)}`));
    li.append(track, " ", el("span", "pairs__value", `${fmt(r.a)} and ${fmt(r.b)} of ${fmt(r.n)}`));
    list.append(li);
  }
  host.replaceChildren(legend(["every", names[0]], ["first", names[1]]), list,
    el("p", "provenance", `Upper bar ${names[0]}, lower bar ${names[1]}, on one scale up to the largest count. Claim ${claim}.`));
}

export function projectChart(host: HTMLElement, data: StudyData): void {
  pairedBars(host, data.projects.map((p) => ({ name: p.name, a: p.every, b: p.first, n: p.n })), ["every-step", "first-step-only"], "C20");
}

export function table2Chart(host: HTMLElement, data: StudyData): void {
  pairedBars(host, data.table2_projects.map((p) => ({ name: p.name, a: p.rango, b: p.tactician, n: p.n })), ["Rango", "Tactician"], "C21");
}

const GROUPS: [string, string][] = [
  ["ablation", "500-theorem ablation set, the paper's Table IV theorems"],
  ["table5", "Historical Table V comparison, withdrawn as a noise estimate"],
  ["benchmark", "Full benchmark, 10,396 theorems"],
  ["cutoff", "Post-cutoff projects, 1,171 theorems"],
];
const AXIS: [number, number] = [-15, 20];
const TICKS = [-10, 0, 10, 20];

// JSON drops a trailing .0 (11.0 arrives as 11); the claims print it, so put it back
export const num = (x: number): string => (Number.isInteger(x) ? x.toFixed(1) : String(x));

function pos(x: number): string {
  return `${((x - AXIS[0]) / (AXIS[1] - AXIS[0])) * 100}%`;
}

function forestRow(r: ForestRow): HTMLElement {
  const li = el("li", `forest__row${r.primary ? " is-primary" : ""}`);
  li.append(el("span", "forest__label", r.label), " ");
  const track = el("span", "forest__track");
  track.setAttribute("aria-hidden", "true");
  const zero = el("span", "forest__zero");
  zero.style.left = pos(0);
  const ci = el("span", "forest__ci");
  ci.style.left = pos(r.ci[0]);
  ci.style.width = `calc(${pos(r.ci[1])} - ${pos(r.ci[0])})`;
  const dot = el("span", "forest__dot");
  dot.style.left = pos(r.value);
  track.append(zero, ci, dot);
  const sign = r.value > 0 ? "+" : "";
  li.append(track, " ", el("span", "forest__value", `${sign}${num(r.value)} (${num(r.ci[0])} to ${num(r.ci[1])})`));
  li.title = `${r.label}: ${sign}${num(r.value)} points, 95% interval ${num(r.ci[0])} to ${num(r.ci[1])}. Claim ${r.claim}.`;
  return li;
}

export function forestPlot(host: HTMLElement, data: StudyData): void {
  const out: HTMLElement[] = [];
  for (const [g, title] of GROUPS) {
    const rows = data.forest.filter((r) => r.group === g);
    if (!rows.length) continue;
    const box = el("div", "forest");
    box.append(el("h3", "forest__title", title));
    const ul = el("ul", "forest__rows");
    rows.forEach((r) => ul.append(forestRow(r)));
    box.append(ul);
    out.push(box);
  }
  const axis = el("div", "forest__axis");
  axis.setAttribute("aria-hidden", "true");
  axis.append(el("span", "forest__axis-spacer"));
  const scale = el("span", "forest__scale");
  for (const t of TICKS) {
    const tick = el("span", "forest__tick", `${t > 0 ? "+" : ""}${t}`);
    tick.style.left = pos(t);
    scale.append(tick);
  }
  axis.append(scale, el("span", "forest__axis-unit", "points"));
  host.replaceChildren(...out, axis);
}

const plural = (n: number, word: string): string => `${n} ${word}${n === 1 ? "" : "s"}`;

// AMENDMENT-1.md Part A as units: the 61 discordant theorems, split by the length of the winning proof. Each cell is a
// theorem's own record (the same half-split glyph as the sheet); the dot marks a one-sentence win; a click opens its case.
export function lengthChart(host: HTMLElement, data: StudyData, onPick: (id: string) => void): void {
  const runs: [Outcome, string][] = [["every", "Every-step only"], ["first", "First-step-only only"]];
  const groups: [LengthCell, string][] = [["one-step", "One sentence"], ["multi-step", "Two or more sentences"]];
  const names = new Map(data.projects.map((p) => [p.project, p.name]));
  const winner = (c: Case) => (c.outcome === "every" ? c.every : c.first);
  const box = el("div", "ledger");
  const said: string[] = [];
  for (const [o, label] of runs) {
    const wins = data.cases.filter((c) => c.outcome === o);
    const run = el("div", "ledger__run");
    run.append(el("p", "ledger__name", `${label}: ${wins.length} wins`));
    const parts: string[] = [];
    for (const [cell, glabel] of groups) {
      const these = wins.filter((c) => c.cell === cell);
      parts.push(`${these.length} ${cell === "one-step" ? "in one sentence" : "longer"}`);
      const line = el("div", "ledger__line");
      line.append(el("span", "ledger__label", `${glabel}, ${these.length}`));
      const cells = el("span", "ledger__cells");
      for (const c of these) {
        const s = el("button", "cell");
        s.type = "button";
        s.tabIndex = -1;
        s.dataset.o = c.outcome;
        s.dataset.id = c.id;
        if (cell === "one-step") s.dataset.cell = "one-step";
        s.innerHTML = '<span class="cell__l" aria-hidden="true"></span><span class="cell__r" aria-hidden="true"></span>';
        s.title = `${names.get(c.project) ?? c.project} ${c.path}, line ${c.line}: winning proof of ${plural(winner(c).sentences ?? 0, "sentence")}`;
        s.setAttribute("aria-label", `Open theorem ${c.id}: ${s.title}. ${label}.`);
        cells.append(s);
      }
      line.append(cells);
      run.append(line);
    }
    said.push(`${label}, ${wins.length} wins: ${parts.join(", ")}`);
    box.append(run);
  }
  box.setAttribute("role", "group");
  box.setAttribute("aria-label", `The discordant theorems by the length of the winning proof. ${said.join(". ")}.`);
  const buttons = Array.from(box.querySelectorAll<HTMLButtonElement>("button[data-id]"));
  const setTabStop = (button: HTMLButtonElement): void => {
    buttons.forEach((entry) => { entry.tabIndex = entry === button ? 0 : -1; });
  };
  if (buttons[0]) setTabStop(buttons[0]);
  buttons.forEach((button) => button.addEventListener("focus", () => setTabStop(button)));
  box.addEventListener("keydown", (e) => {
    const button = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-id]");
    if (!button) return;
    const index = buttons.indexOf(button);
    let next: number;
    if (e.key === "Home") next = 0;
    else if (e.key === "End") next = buttons.length - 1;
    else if (e.key === "ArrowRight" || e.key === "ArrowDown") next = (index + 1) % buttons.length;
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") next = (index - 1 + buttons.length) % buttons.length;
    else return;
    e.preventDefault();
    buttons[next].focus();
  });
  box.addEventListener("click", (e) => {
    const id = (e.target as HTMLElement).closest<HTMLElement>(".cell")?.dataset.id;
    if (id) onPick(id);
  });
  host.replaceChildren(box, el("p", "provenance",
    "One cell per theorem; the dot marks a one-sentence win. Use Tab to enter the chart and arrow keys to choose a theorem. Enter or Space opens its case. Claims C22 and C23."));
}

// Phone hero figure: the 61 discordant theorems as one strip of cells (every-step-only wins, then first-step-only wins;
// one-sentence wins, dotted, lead each run). Same records as the length ledger.
export function heroMini(host: HTMLElement, data: StudyData): void {
  const order = (c: Case) => (c.outcome === "every" ? 0 : 2) + (c.cell === "one-step" ? 0 : 1);
  const wins = data.cases.filter((c) => c.outcome === "every" || c.outcome === "first").sort((a, b) => order(a) - order(b));
  const n = (o: Outcome) => wins.filter((c) => c.outcome === o).length;
  const cells = el("div", "mini__cells");
  cells.setAttribute("aria-hidden", "true");
  for (const c of wins) {
    const s = el("span", "cell");
    s.dataset.o = c.outcome;
    if (c.cell === "one-step") s.dataset.cell = "one-step";
    s.innerHTML = '<span class="cell__l"></span><span class="cell__r"></span>';
    cells.append(s);
  }
  host.replaceChildren(el("p", "mini__run", `Wins: ${n("every")} every-step, ${n("first")} first-step-only`), cells);
}
