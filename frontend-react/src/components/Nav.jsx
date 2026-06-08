import { Link, NavLink } from "react-router-dom";

// `variant` controls which links appear:
//  - "landing": anchor links to sections on the home page (matches index.html)
//  - "pages":   simple Home / Editor / Docs links (matches editor.html & docs.html)
export default function Nav({ variant = "pages" }) {
  return (
    <nav className="nav">
      <Link className="brand" to="/" aria-label="Kidlang home">
        <span>kid</span>lang
      </Link>

      {variant === "landing" ? (
        <>
          <div className="nav-links">
            <a href="#language">Language</a>
            <a href="#live-demo">Live Demo</a>
            <a href="#syntax">Syntax</a>
            <Link to="/docs">Docs</Link>
          </div>
          <Link className="btn btn-small" to="/editor">
            Open Editor
          </Link>
        </>
      ) : (
        <div className="nav-links">
          <NavLink to="/" end>
            Home
          </NavLink>
          <NavLink to="/editor">Editor</NavLink>
          <NavLink to="/docs">Docs</NavLink>
        </div>
      )}
    </nav>
  );
}
