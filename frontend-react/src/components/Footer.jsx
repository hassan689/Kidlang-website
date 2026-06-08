import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-inner">
        <Link className="brand" to="/">
          <span>kid</span>lang
        </Link>
        <p>Programming made readable for kids, classrooms, and first-time makers.</p>
      </div>
    </footer>
  );
}
