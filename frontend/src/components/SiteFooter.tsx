import { Link } from "react-router-dom";
import seo from "../content/seoPages.json";

export function SiteFooter() {
  return (
    <footer className="border-t border-[var(--color-border)] px-4 py-8 sm:px-6">
      <nav
        aria-label="Learn more"
        className="mx-auto flex max-w-4xl flex-wrap justify-center gap-x-6 gap-y-2 text-sm text-[var(--color-ink-muted)]"
      >
        <Link to="/" className="hover:text-[var(--color-ink)]">
          Home
        </Link>
        {seo.pages.map((p) => (
          <Link key={p.slug} to={`/${p.slug}`} className="hover:text-[var(--color-ink)]">
            {p.navLabel}
          </Link>
        ))}
      </nav>
      <p className="mt-4 text-center text-xs text-[var(--color-ink-faint)]">
        © {new Date().getFullYear()} Product Finder
      </p>
    </footer>
  );
}
