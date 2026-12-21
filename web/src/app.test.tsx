import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, expect, test, vi } from "vitest";

import { AnnotatedSource } from "./components/AnnotatedSource";
import { ReportView } from "./pages/Report";
import { Start } from "./pages/Start";
import type { Finding, Report } from "./types";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const finding: Finding = {
  rule: "function-name",
  category: "pep8",
  path: "a.py",
  line: 2,
  message: "Function name 'doIt' is not snake_case.",
  suggestion: "Use lowercase words.",
};

const report: Report = {
  version: 1,
  name: "demo",
  files: 1,
  lines: 3,
  incomplete: false,
  disabled: [],
  findings: [finding],
  failures: [],
  scores: {
    pep8: { score: 99, penalty: 1, lines: 3 },
    course: null,
    completeness: null,
    defensive: null,
    overall: 99,
  },
  grade: "A",
};

const inRouter = (node: React.ReactNode) => render(<MemoryRouter>{node}</MemoryRouter>);

test("shows the API's message when a check fails", async () => {
  const reply = new Response(JSON.stringify({ detail: "Repository not found." }), {
    status: 404,
  });
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(reply));
  inRouter(<Start />);

  fireEvent.change(screen.getByLabelText(/repository link/i), {
    target: { value: "github.com/me/none" },
  });
  fireEvent.click(screen.getByRole("button", { name: /inspect link/i }));

  expect((await screen.findByRole("alert")).textContent).toContain("Repository not found.");
});

test("submits a repository check and shows progress", async () => {
  const result = { id: "abc123", report, sources: { "a.py": "x = 1\n" } };
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(
    new Response(JSON.stringify(result), { status: 200 }),
  ));
  inRouter(<Start />);

  fireEvent.change(screen.getByLabelText(/repository link/i), {
    target: { value: "https://github.com/me/project" },
  });
  fireEvent.click(screen.getByRole("button", { name: /inspect link/i }));

  expect((await screen.findByRole("status")).textContent).toContain("Inspecting your project");
  expect(fetch).toHaveBeenCalledWith("/api/checks/github", expect.objectContaining({ method: "POST" }));
});

test("refuses a large ZIP before uploading it", async () => {
  const send = vi.fn();
  vi.stubGlobal("fetch", send);
  inRouter(<Start />);
  const file = new File([new Uint8Array(4 * 1024 * 1024 + 1)], "big.zip");

  fireEvent.change(screen.getByLabelText(/zip file/i), { target: { files: [file] } });

  expect((await screen.findByRole("alert")).textContent).toContain("4 MB");
  expect(send).not.toHaveBeenCalled();
});

test("puts a finding beside its line and renders source as text", () => {
  const source = "x = 1\ndef doIt():\n    return '<b>bold</b>'\n";
  const { container } = render(<AnnotatedSource source={source} findings={[finding]} />);

  const row = container.querySelector('[data-line="2"]')!;

  expect(row.textContent).toContain("def doIt():");
  expect(row.textContent).toContain("not snake_case");
  expect(container.querySelector("b")).toBeNull();
});

test("lists findings when the report has no source code", () => {
  inRouter(<ReportView result={{ report, sources: {} }} />);

  expect(screen.getByText(/not snake_case/)).toBeTruthy();
});

test("offers a PDF download for the final report", () => {
  inRouter(<ReportView result={{ report, sources: {} }} />);

  expect(screen.getByRole("button", { name: /download pdf report/i })).toBeTruthy();
});

test("filters a report by category and file", () => {
  const second = { ...finding, rule: "function-length", category: "course" as const, path: "b.py" };
  const filteredReport = { ...report, findings: [finding, second] };
  inRouter(<ReportView result={{ report: filteredReport, sources: {} }} />);

  fireEvent.click(screen.getByRole("button", { name: "PEP 8" }));
  expect(screen.getByText(/not snake_case/)).toBeTruthy();
  expect(screen.queryByText(/function-length/)).toBeNull();

  fireEvent.change(screen.getByLabelText("File"), { target: { value: "a.py" } });
  expect(screen.getAllByText("a.py").length).toBeGreaterThan(0);
});

test("says why a project is not graded", () => {
  const scores = { pep8: null, course: null, completeness: null, defensive: null, overall: null };
  const empty = { ...report, files: 0, findings: [], scores, grade: null, incomplete: true };

  inRouter(<ReportView result={{ report: empty, sources: {} }} />);

  expect(screen.getByText("Not graded")).toBeTruthy();
  expect(screen.getByText(/no python file could be checked/i)).toBeTruthy();
});
