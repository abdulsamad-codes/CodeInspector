import { CATEGORY_NAMES, type Category, type Report } from "../types";

export function GradeStamp({ report }: { report: Report }) {
  const categories = Object.keys(CATEGORY_NAMES) as Category[];
  return (
    <section className="grade" aria-label="Grade">
      <p className={report.grade ? "stamp" : "stamp blank"}>
        <span className="letter">{report.grade ?? "Not graded"}</span>
        {report.grade && <span>{report.scores.overall} / 100</span>}
        {report.grade && report.incomplete && <span>incomplete</span>}
      </p>
      {report.grade ? (
        <table className="arithmetic">
          <caption>Each score is 100 minus penalty points per 100 lines. Scores and their average are rounded down.</caption>
          <tbody>
            {categories.map((category) => {
              const entry = report.scores[category];
              return (
                <tr key={category}>
                  <th scope="row">{CATEGORY_NAMES[category]}</th>
                  <td>{entry ? `100 − ${entry.penalty} × 100 / ${Math.max(entry.lines, 100)}` : "turned off"}</td>
                  <td className="total">{entry?.score ?? "–"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      ) : (
        <p>No Python file could be checked, so there is no score.</p>
      )}
    </section>
  );
}
