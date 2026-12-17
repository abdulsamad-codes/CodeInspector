import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router";

import { checkLink, checkZip } from "../api";
import { AnnotatedSource } from "../components/AnnotatedSource";
import type { CheckResult, Finding } from "../types";

const SAMPLE = "def CalcTotal(items, tax, discount):\n    for item in items:\n        if item:\n            break\n";

const SAMPLE_FINDINGS: Finding[] = [
  { rule: "function-name", category: "pep8", path: "shop.py", line: 1, message: "'CalcTotal' is not snake_case.", suggestion: "Write calc_total." },
  { rule: "loop-control", category: "course", path: "shop.py", line: 4, message: "'break' changes the loop flow.", suggestion: "Use the loop condition." },
];

export function Start() {
  const navigate = useNavigate();
  const [link, setLink] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function inspect(check: () => Promise<CheckResult>) {
    setBusy(true);
    setError("");
    try {
      const result = await check();
      navigate(`/report/${result.id ?? "unsaved"}`, { state: result });
    } catch (problem) {
      setError((problem as Error).message);
      setBusy(false);
    }
  }

  function submitLink(event: FormEvent) {
    event.preventDefault();
    inspect(() => checkLink(link));
  }

  return (
    <div className="start">
      <div className="intro">
        <h1>Your code, marked up.</h1>
        <p>
          CodeInspector reads a Python project without running it, checks PEP 8, clean code rules and
          completeness, and writes each problem beside the line that causes it.
        </p>
      </div>

      <div className="intake">
        <form onSubmit={submitLink}>
          <label htmlFor="link">GitHub repository link</label>
          <div className="field-row">
            <input id="link" value={link} required placeholder="github.com/owner/project" onChange={(e) => setLink(e.target.value)} />
            <button type="submit" disabled={busy}>Inspect link</button>
          </div>
        </form>
        <p className="or">or</p>
        <label htmlFor="zip">ZIP file of your project (4 MB at most)</label>
        <input
          id="zip"
          type="file"
          accept=".zip"
          disabled={busy}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) inspect(() => checkZip(file));
            e.target.value = "";
          }}
        />
        <p className="small">
          Files with problems are saved with the report. Anyone who has the report link can read them,
          so do not submit private code or passwords.
        </p>
        <p role="status" className="busy">{busy ? "Inspecting your project…" : ""}</p>
        {error && <p role="alert" className="error">{error}</p>}
      </div>

      <figure className="sample">
        <AnnotatedSource source={SAMPLE} findings={SAMPLE_FINDINGS} />
        <figcaption>An example of the marks you get back.</figcaption>
      </figure>
    </div>
  );
}
