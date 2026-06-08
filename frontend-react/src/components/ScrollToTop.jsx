import { useEffect } from "react";
import { useLocation } from "react-router-dom";

// On every route change, scroll back to the top — or, if the URL has a hash
// (e.g. /#live-demo), smoothly scroll that section into view. Without this,
// React Router keeps the previous scroll position when navigating between pages.
export default function ScrollToTop() {
  const { pathname, hash } = useLocation();

  useEffect(() => {
    if (hash) {
      const el = document.querySelector(hash);
      if (el) {
        el.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, [pathname, hash]);

  return null;
}
