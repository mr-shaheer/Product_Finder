import { Link, useParams } from "react-router-dom";
import seo from "../content/seoPages.json";

const SITE = "https://productfinder-ai.vercel.app";

export default function ContentPage() {
  const { slug } = useParams();
  const page = seo.pages.find((p) => p.slug === slug);

  if (!page) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-24 text-center sm:px-6">
        <title>Page not found | Product Finder</title>
        <meta name="robots" content="noindex" />
        <h1 className="text-2xl font-medium text-[var(--color-ink)]">Page not found</h1>
        <p className="mt-2 text-[var(--color-ink-muted)]">That page does not exist.</p>
        <Link to="/" className="mt-6 inline-block text-[var(--color-accent)] underline">
          Back to Product Finder
        </Link>
      </div>
    );
  }

  const others = seo.pages.filter((p) => p.slug !== page.slug);

  return (
    <article className="mx-auto max-w-2xl px-4 py-12 sm:px-6">
      <title>{page.title}</title>
      <meta name="description" content={page.description} />
      <link rel="canonical" href={`${SITE}/${page.slug}`} />

      <p className="text-xs font-medium uppercase tracking-wide text-[var(--color-ink-faint)]">
        Product Finder
      </p>
      <h1 className="mt-2 text-3xl font-medium tracking-tight text-[var(--color-ink)] sm:text-4xl">
        {page.h1}
      </h1>
      <p className="mt-4 text-[15px] leading-relaxed text-[var(--color-ink-muted)]">
        {page.intro}
      </p>

      {page.sections.map((s) => (
        <section key={s.heading} className="mt-10">
          <h2 className="text-xl font-medium tracking-tight text-[var(--color-ink)]">
            {s.heading}
          </h2>
          <p className="mt-3 text-[15px] leading-relaxed text-[var(--color-ink-muted)]">
            {s.text}
          </p>
        </section>
      ))}

      <div className="mt-12 rounded-2xl border border-[var(--color-border)] bg-[var(--color-surface)] p-6 text-center">
        <p className="text-base font-medium text-[var(--color-ink)]">Ready to try it?</p>
        <Link
          to="/"
          className="mt-4 inline-block rounded-full bg-[var(--color-accent)] px-5 py-2 text-sm font-medium text-[var(--color-accent-ink)]"
        >
          Search for a product
        </Link>
      </div>

      <nav aria-label="More guides" className="mt-8 text-sm text-[var(--color-ink-muted)]">
        <p className="mb-2 font-medium text-[var(--color-ink)]">More guides</p>
        <ul className="space-y-1">
          {others.map((p) => (
            <li key={p.slug}>
              <Link to={`/${p.slug}`} className="text-[var(--color-accent)] hover:underline">
                {p.h1}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </article>
  );
}
