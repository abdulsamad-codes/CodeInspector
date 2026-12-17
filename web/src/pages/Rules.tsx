import { useEffect, useState } from "react";

import { getRules } from "../api";
import { CATEGORY_NAMES, type Category, type Rule } from "../types";

export function Rules() {
  const [rules, setRules] = useState<Rule[] | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getRules().then(setRules, (problem: Error) => setError(problem.message));
  }, []);

  return (
    <div className="page">
      <h1>Rules</h1>
      <p>
        PEP 8 text below is read from <a href="https://peps.python.org/pep-0008/">peps.python.org</a>.
        Course rules come from the Software Construction slides and are not part of PEP 8.
      </p>
      {error && <p role="alert" className="error">{error}</p>}
      {!rules && !error && <p role="status">Loading the rules…</p>}
      {rules &&
        (Object.keys(CATEGORY_NAMES) as Category[]).map((category) => (
          <section key={category}>
            <h2>{CATEGORY_NAMES[category]}</h2>
            <dl className="rules">
              {rules
                .filter((rule) => rule.category === category)
                .map((rule) => (
                  <div key={rule.rule_id}>
                    <dt>
                      {rule.title} <code>{rule.rule_id}</code>
                    </dt>
                    <dd>
                      {rule.guidance && <blockquote>{rule.guidance}</blockquote>}
                      <span className="small">Penalty: {rule.weight} point(s) each</span>
                    </dd>
                  </div>
                ))}
            </dl>
          </section>
        ))}
    </div>
  );
}
