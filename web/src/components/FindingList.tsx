import type { Finding } from "../types";

export function FindingList({ findings }: { findings: Finding[] }) {
  return (
    <ul className="finding-list">
      {findings.map((finding, index) => (
        <li key={`${finding.rule}-${index}`}>
          <span className="where">{finding.line === null ? "project" : `line ${finding.line}`}</span>
          <p>
            <strong>{finding.message}</strong> {finding.suggestion}
          </p>
        </li>
      ))}
    </ul>
  );
}
