// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Run { proved: boolean; seconds?: number; tactics?: number; sentences?: number }
export type Outcome = "both" | "every" | "first" | "neither";
// for a discordant theorem: is the winning proof one sentence (the one-step cell) or longer
export type LengthCell = "one-step" | "multi-step" | null;
export interface Case {
  id: string; project: string; path: string; line: number; human_tactics: number;
  every: Run; first: Run; no_lemmas: boolean; no_proofs: boolean; outcome: Outcome; cell: LengthCell;
}
export interface ProjectRow { project: string; name: string; n: number; every: number; first: number; both: number; every_only: number; first_only: number; neither: number }
export interface Table2Row { project: string; name: string; n: number; rango: number; tactician: number }
export interface ForestRow { id: string; group: string; label: string; value: number; ci: [number, number]; claim: string; primary: boolean }
export interface Claim { id: string; text: string; label: string; display_values: string[] }

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  projects: ProjectRow[];
  table2_projects: Table2Row[];
  forest: ForestRow[];
  cases: Case[];
  saved_case: string;
  source: Record<string, string>;
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  const ok = data && data.schema === 1 && Array.isArray(data.claims) && Array.isArray(data.cases) && data.cases.length > 0
    && Array.isArray(data.projects) && Array.isArray(data.forest) && typeof data.saved_case === "string";
  if (!ok) throw new Error("unexpected data shape");
  return data;
}

export const projectName = (data: StudyData, id: string): string => data.projects.find((p) => p.project === id)?.name ?? id;
