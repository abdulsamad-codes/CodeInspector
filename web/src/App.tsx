import { Link, NavLink, Route, Routes } from "react-router";

import { About } from "./pages/About";
import { Download } from "./pages/Download";
import { Report } from "./pages/Report";
import { Rules } from "./pages/Rules";
import { Start } from "./pages/Start";

export function App() {
  return (
    <>
      <a className="skip" href="#main" onClick={(e) => { e.preventDefault(); document.getElementById("main")?.focus(); }}>
        Skip to content
      </a>
      <header className="masthead">
        <Link to="/" className="wordmark">CodeInspector</Link>
        <nav aria-label="Main">
          <NavLink to="/" end>Inspect</NavLink>
          <NavLink to="/rules">Rules</NavLink>
          <NavLink to="/how-it-works">How it works</NavLink>
          <NavLink to="/download">Download</NavLink>
        </nav>
      </header>
      <main id="main" tabIndex={-1}>
        <Routes>
          <Route path="/" element={<Start />} />
          <Route path="/report/:id" element={<Report />} />
          <Route path="/rules" element={<Rules />} />
          <Route path="/how-it-works" element={<About />} />
          <Route path="/download" element={<Download />} />
          <Route path="*" element={<div className="page"><h1>Page not found</h1><Link to="/">Check a project</Link></div>} />
        </Routes>
      </main>
      <footer>
        <p>Abdul Samad · Software Construction and Development, IMSciences</p>
        <a href="https://github.com/abdulsamad-codes/CodeInspector">Source on GitHub</a>
      </footer>
    </>
  );
}
