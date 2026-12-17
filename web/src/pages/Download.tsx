const RELEASE = "https://github.com/abdulsamad-codes/CodeInspector/releases/latest/download/CodeInspector.exe";

export function Download() {
  return (
    <div className="page">
      <h1>Check on your own computer</h1>
      <p>
        <code>CodeInspector.exe</code> runs the same checks on a folder without uploading it. It needs
        64-bit Windows and no Python installation.
      </p>
      <p><a className="action" href={RELEASE}>Download CodeInspector.exe</a></p>
      <h2>Use it</h2>
      <p>Double-click it and type the folder to check, or run it in a terminal:</p>
      <pre className="command" tabIndex={0}><code>{"CodeInspector.exe C:\\path\\to\\project --html report.html\nCodeInspector.exe C:\\path\\to\\project --share"}</code></pre>
      <p>
        <code>--share</code> uploads the report, never your source code, and prints a link to it.
      </p>
      <p className="small">Windows may warn that the publisher is unknown, because the file is not signed.</p>
    </div>
  );
}
