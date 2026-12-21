export type Category = "pep8" | "course" | "completeness" | "defensive";

export interface Finding {
  rule: string;
  category: Category;
  path: string;
  line: number | null;
  message: string;
  suggestion: string;
}

export interface Failure {
  path: string;
  line: number | null;
  message: string;
}

export interface Score {
  score: number;
  penalty: number;
  lines: number;
}

export interface Report {
  version: number;
  name: string;
  files: number;
  lines: number;
  incomplete: boolean;
  disabled: string[];
  findings: Finding[];
  failures: Failure[];
  scores: Record<Category, Score | null> & { overall: number | null };
  grade: string | null;
}

export interface CheckResult {
  id?: string | null;
  report: Report;
  sources: Record<string, string>;
}

export interface Rule {
  rule_id: string;
  category: Category;
  title: string;
  weight: number;
  pep8_anchor: string | null;
  guidance: string | null;
}

export const CATEGORY_NAMES: Record<Category, string> = {
  pep8: "PEP 8",
  course: "Course rules",
  completeness: "Completeness",
  defensive: "Defensive programming",
};
