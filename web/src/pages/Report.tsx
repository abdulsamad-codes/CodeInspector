import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router";

import { downloadReportPdf, getReport } from "../api";
import { AnnotatedSource } from "../components/AnnotatedSource";
import { FindingList } from "../components/FindingList";
import { GradeStamp } from "../components/GradeStamp";
import { CATEGORY_NAMES, type Category, type CheckResult, type Finding } from "../types";

export function Report() {
  const { id = "" } = useParams();
  const passed = useLocation().state as CheckResult | null;
  const [result, setResult] = useState<CheckResult | null>(passed);
  const [error, setError] = useState("");

  useEffect(() => {
    if (passed) return setResult(passed);
    setResult(null);
    setError("");
    getReport(id).then(setResult, (problem: Error) => setError(problem.message));
  }, [id, passed]);

  if (error) {
    return (
      <div role="alert" className="page">
        <h1>Report not available</h1>
        <p className="error">{error}</p>
        <Link to="/">Check a project</Link>
      </div>
    );
  }
  if (!result) return <p role="status" className="page">Loading the report…</p>;
  return <ReportView result={result} saved={id !== "unsaved"} />;
}

function groupByPath(findings: Finding[]): [string, Finding[]][] {
  const groups = new Map<string, Finding[]>();
  findings.forEach((f) => groups.set(f.path, [...(groups.get(f.path) ?? []), f]));
  return [...groups];
}

export function ReportView({ result, saved = false }: { result: CheckResult; saved?: boolean }) {
  const { report, sources } = result;
  const [category, setCategory] = useState<Category | "all">("all");
  const [file, setFile] = useState("all");
  const [copied, setCopied] = useState(false);
  const [pdfBusy, setPdfBusy] = useState(false);
  const shown = report.findings.filter(
    (f) => (category === "all" || f.category === category) && (file === "all" || f.path === file),
  );
  const paths = [...new Set(report.findings.map((f) => f.path))];
  const options: (Category | "all")[] = ["all", "pep8", "course", "completeness", "defensive"];

  return (
    <div className="page report">
      <header className="title-block">
        <div className="title-name">
          <h1>{report.name}</h1>
          <dl>
            <div><dt>Files</dt><dd>{report.files}</dd></div>
            <div><dt>Lines</dt><dd>{report.lines}</dd></div>
            <div><dt>Problems</dt><dd>{report.findings.length}</dd></div>
          </dl>
          {saved && (
            <button type="button" className="quiet" onClick={() => navigator.clipboard.writeText(location.href).then(() => setCopied(true))}>
              {copied ? "Link copied" : "Copy report link"}
            </button>
          )}
          <button type="button" className="quiet" disabled={pdfBusy} onClick={async () => {
            setPdfBusy(true);
            try {
              const blob = await downloadReportPdf(report);
              const url = URL.createObjectURL(blob);
              const link = document.createElement("a");
              link.href = url;
              link.download = `${report.name || "codeinspector"}-report.pdf`;
              link.click();
              URL.revokeObjectURL(url);
            } finally {
              setPdfBusy(false);
            }
          }}>{pdfBusy ? "Preparing PDF…" : "Download PDF report"}</button>
        </div>
        <GradeStamp report={report} />
      </header>

      {report.failures.length > 0 && (
        <section className="failures">
          <h2>Files that could not be checked</h2>
          <ul>
            {report.failures.map((f) => (
              <li key={f.path}><code>{f.path}{f.line === null ? "" : `:${f.line}`}</code> {f.message}</li>
            ))}
          </ul>
        </section>
      )}

      <div className="filters">
        <div role="group" aria-label="Kind of problem">
          {options.map((option) => (
            <button key={option} type="button" className="quiet" aria-pressed={category === option} onClick={() => setCategory(option)}>
              {option === "all" ? "All" : CATEGORY_NAMES[option]}
            </button>
          ))}
        </div>
        <label>
          File{" "}
          <select value={file} onChange={(e) => setFile(e.target.value)}>
            <option value="all">All files</option>
            {paths.map((path) => (
              <option key={path} value={path}>{path === "." ? "Whole project" : path}</option>
            ))}
          </select>
        </label>
      </div>

      {shown.length === 0 && <p className="empty">No problems of this kind. Nothing to mark.</p>}
      {groupByPath(shown).map(([path, findings]) => (
        <section key={path} className="file">
          <h2>{path === "." ? "Whole project" : path}</h2>
          {path in sources ? (
            <AnnotatedSource source={sources[path]} findings={findings} />
          ) : (
            <FindingList findings={findings} />
          )}
        </section>
      ))}
    </div>
  );
}
