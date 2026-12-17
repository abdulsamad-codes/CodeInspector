import type { CSSProperties } from "react";

import type { Finding } from "../types";

const CONTEXT = 2;

interface Row {
  number: number;
  text: string;
  notes: Finding[];
  skipped: boolean;
}

/** Keep the lines near findings so long files stay readable. */
function visibleRows(source: string, findings: Finding[]): Row[] {
  const lines = source.replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n");
  const marked = findings.map((f) => f.line ?? 1);
  const near = (n: number) => marked.some((m) => Math.abs(m - n) <= CONTEXT);
  const rows: Row[] = [];
  lines.forEach((text, index) => {
    const number = index + 1;
    if (!near(number)) return;
    const notes = findings.filter((f) => (f.line ?? 1) === number);
    const skipped = number > (rows.at(-1)?.number ?? 0) + 1;
    rows.push({ number, text, notes, skipped });
  });
  return rows;
}

export function AnnotatedSource({ source, findings }: { source: string; findings: Finding[] }) {
  let marks = 0;
  return (
    <ol className="sheet-code">
      {visibleRows(source, findings).map((row) => (
        <li key={row.number} data-line={row.number} className={row.notes.length ? "row marked" : "row"}>
          {row.skipped && <span className="gap">lines not shown</span>}
          <span className="number">{row.number}</span>
          <pre className="code">
            <code>{row.text || " "}</code>
          </pre>
          {row.notes.length > 0 && (
            <ul className="notes">
              {row.notes.map((note) => {
                marks += 1;
                const delay = { "--order": marks } as CSSProperties;
                return (
                  <li key={`${note.rule}-${marks}`} className="note" style={delay}>
                    <span className={`balloon ${note.category}`} aria-hidden="true">{marks}</span>
                    <p>
                      <strong>{note.message}</strong> {note.suggestion}
                    </p>
                  </li>
                );
              })}
            </ul>
          )}
        </li>
      ))}
    </ol>
  );
}
