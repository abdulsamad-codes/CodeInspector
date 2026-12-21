export function About() {
  return (
    <div className="page">
      <h1>How it works</h1>
      <ol className="steps">
        <li><h2>Read</h2><p>Python files are found in your project. Virtual environments, build folders and links are skipped.</p></li>
        <li><h2>Parse</h2><p>Each file is read as text and turned into a syntax tree. Your code is never run or imported.</p></li>
        <li><h2>Check</h2><p>PEP 8, course function rules, completeness, and defensive programming: unchecked input, unsafe conversions, silent exceptions, and mutable defaults.</p></li>
        <li><h2>Score</h2><p>Each kind of problem has a weight. Penalties are divided by the size of the project, and the arithmetic is shown.</p></li>
      </ol>
      <p>
        These checks give feedback. They cannot prove that a program is correct, that names are meaningful,
        or who wrote the code.
      </p>
      <p>
        Settings: add <code>codeinspector.toml</code> to your project to change limits or turn rules off.
      </p>
    </div>
  );
}
