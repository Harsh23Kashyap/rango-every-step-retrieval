import type { Case, Outcome, StudyData } from "./data";

// "short": the discordant theorems whose winning proof is one sentence
export type Filter = { outcome: "all" | "short" | Outcome; project: string };

export const OUTCOME_TEXT: Record<Outcome, string> = {
  both: "both runs proved it",
  every: "only every-step proved it",
  first: "only first-step-only proved it",
  neither: "neither run proved it",
};

export const caseName = (c: Case, project: string): string => `${project} ${c.path}, line ${c.line}`;

export const matches = (c: Case, f: Filter): boolean =>
  (f.outcome === "all" || (f.outcome === "short" ? c.cell === "one-step" : c.outcome === f.outcome))
  && (f.project === "all" || c.project === f.project);

export const cellText = (c: Case): string =>
  c.cell === "one-step" ? "; the winning proof is one sentence" : c.cell === "multi-step" ? "; the winning proof is longer than one sentence" : "";

interface SheetOptions {
  data: StudyData;
  host: HTMLElement;
  interactive: boolean;
  onSelect: (id: string, from: "pointer" | "keyboard") => void;
}

// One sheet: a block per project (largest first), one button per theorem, the cell's two halves filled by
// the two runs. Only the selected cell is in the tab order; arrow keys move within the visible cells.
export class Sheet {
  private cells = new Map<string, HTMLElement>();
  private order: string[] = [];
  private emptyNotes = new Map<string, HTMLElement>();
  private blocks = new Map<string, HTMLElement>();

  constructor(private o: SheetOptions) {
    const names = new Map(o.data.projects.map((p) => [p.project, p.name]));
    const frag = document.createDocumentFragment();
    for (const p of o.data.projects) {
      const block = document.createElement("div");
      block.className = "block";
      block.dataset.project = p.project;
      const head = document.createElement("p");
      head.className = "block__name";
      head.textContent = `${p.name} ${p.n}`;
      const grid = document.createElement("div");
      grid.className = "block__cells";
      if (o.interactive) {
        grid.setAttribute("role", "group");
        grid.setAttribute("aria-label", `${p.name}, ${p.n} theorems`);
      }
      for (const c of o.data.cases.filter((x) => x.project === p.project)) {
        // the overview sheet is one picture (role img); only the application's sheet holds 500 buttons
        const b = document.createElement(o.interactive ? "button" : "span");
        b.className = "cell";
        b.dataset.o = c.outcome;
        b.dataset.id = c.id;
        if (o.interactive && c.cell === "one-step") b.dataset.cell = "one-step";
        b.innerHTML = '<span class="cell__l"></span><span class="cell__r"></span>';
        if (o.interactive) {
          (b as HTMLButtonElement).type = "button";
          b.tabIndex = -1;
          b.setAttribute("aria-label", `${caseName(c, names.get(c.project) ?? c.project)}: ${OUTCOME_TEXT[c.outcome]}${cellText(c)}`);
          b.addEventListener("click", () => o.onSelect(c.id, "pointer"));
          b.addEventListener("keydown", (e) => this.key(e as KeyboardEvent, c.id));
        } else {
          b.title = `${caseName(c, names.get(c.project) ?? c.project)}: ${OUTCOME_TEXT[c.outcome]}`;
        }
        grid.append(b);
        this.cells.set(c.id, b);
        this.order.push(c.id);
      }
      const empty = document.createElement("p");
      empty.className = "block__empty";
      empty.hidden = true;
      block.append(head, grid, empty);
      this.emptyNotes.set(p.project, empty);
      this.blocks.set(p.project, block);
      frag.append(block);
    }
    o.host.replaceChildren(frag);
    if (!o.interactive) {
      o.host.setAttribute("role", "img");
      o.host.setAttribute("aria-label", "Theorem sheet overview: 500 cells in 12 project blocks; 100 proved by both runs, 50 only by every-step, 11 only by first-step-only, 339 by neither. The sheet further down lists every theorem.");
      o.host.addEventListener("click", (e) => {
        const id = (e.target as HTMLElement).closest<HTMLElement>(".cell")?.dataset.id;
        if (id) o.onSelect(id, "pointer");
      });
    }
  }

  apply(f: Filter, outcomeLabel: string): number {
    let shown = 0;
    for (const c of this.o.data.cases) {
      const on = matches(c, f);
      this.cells.get(c.id)!.hidden = !on;
      if (on) shown++;
    }
    for (const p of this.o.data.projects) {
      const block = this.blocks.get(p.project)!;
      const inProject = f.project === "all" || f.project === p.project;
      block.hidden = !inProject;
      const any = this.o.data.cases.some((c) => c.project === p.project && matches(c, f));
      const note = this.emptyNotes.get(p.project)!;
      note.hidden = any || !inProject;
      note.textContent = `No theorem in ${p.name} falls in "${outcomeLabel}". Choose All outcomes or another project.`;
    }
    return shown;
  }

  select(id: string, focus: boolean): void {
    for (const [cid, b] of this.cells) {
      const on = cid === id;
      b.classList.toggle("is-selected", on);
      if (this.o.interactive) {
        b.setAttribute("aria-pressed", on ? "true" : "false");
        b.tabIndex = on ? 0 : -1;
      }
    }
    if (focus) this.cells.get(id)?.focus();
  }

  highlight(project: string | null): void {
    this.o.host.classList.toggle("has-lit", project !== null);
    for (const [, block] of this.blocks) block.classList.toggle("is-lit", project !== null && block.dataset.project === project);
  }

  private visible(): string[] {
    return this.order.filter((id) => !this.cells.get(id)!.hidden);
  }

  private key(e: KeyboardEvent, id: string): void {
    const vis = this.visible();
    const i = vis.indexOf(id);
    if (i < 0) return;
    const cell = this.cells.get(id)!;
    const perRow = Math.max(1, Math.round((cell.parentElement!.clientWidth + 2) / (cell.offsetWidth + 2)));
    const step: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: perRow, ArrowUp: -perRow };
    let j: number | null = null;
    if (e.key in step) j = Math.max(0, Math.min(vis.length - 1, i + step[e.key]));
    else if (e.key === "Home") j = 0;
    else if (e.key === "End") j = vis.length - 1;
    if (j === null) return;
    e.preventDefault();
    this.o.onSelect(vis[j], "keyboard");
  }
}
