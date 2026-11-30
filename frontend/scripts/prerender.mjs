// Runs after `vite build`. Writes a real HTML file for the homepage and every
// content page, so Google sees the title, description and text without running JavaScript.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const SITE = "https://productfinder-ai.vercel.app"; // change this if you add a custom domain
const root = process.cwd();
const dist = join(root, "dist");
const { home, pages } = JSON.parse(
  readFileSync(join(root, "src", "content", "seoPages.json"), "utf8"),
);
const template = readFileSync(join(dist, "index.html"), "utf8");

const esc = (s) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// Replace a pattern, and fail loudly if it is not there (so a silent no-op cannot ship).
function swap(html, re, replacement, label) {
  if (!re.test(html)) throw new Error(`prerender: could not find ${label} in dist/index.html`);
  return html.replace(re, () => replacement);
}

function setMeta(html, attr, name, value) {
  const re = new RegExp(`<meta\\s+${attr}="${name}"\\s+content="[^"]*"\\s*/?>`);
  return swap(html, re, `<meta ${attr}="${name}" content="${esc(value)}" />`, `meta ${name}`);
}

const nav =
  `<nav><a href="/">Home</a>` +
  pages.map((p) => ` · <a href="/${p.slug}">${esc(p.navLabel)}</a>`).join("") +
  `</nav>`;

function body({ h1, intro, sections }) {
  return (
    `<div style="max-width:42rem;margin:0 auto;padding:2rem 1rem;line-height:1.6">` +
    `<h1>${esc(h1)}</h1><p>${esc(intro)}</p>` +
    sections.map((s) => `<h2>${esc(s.heading)}</h2><p>${esc(s.text)}</p>`).join("") +
    nav +
    `</div>`
  );
}

// React replaces everything inside #root as soon as the app loads.
const withBody = (html, content) =>
  swap(html, /<div id="root"><\/div>/, `<div id="root">${content}</div>`, "#root");

// 1) Homepage: keep the page as built, add the text inside #root.
writeFileSync(join(dist, "index.html"), withBody(template, body(home)));

// 2) One folder per content page, e.g. dist/how-it-works/index.html
for (const page of pages) {
  const url = `${SITE}/${page.slug}`;
  let html = template;
  html = swap(html, /<title>[^<]*<\/title>/, `<title>${esc(page.title)}</title>`, "<title>");
  html = swap(html, /<link rel="canonical"[^>]*>/, `<link rel="canonical" href="${url}" />`, "canonical");
  html = setMeta(html, "name", "description", page.description);
  html = setMeta(html, "property", "og:title", page.title);
  html = setMeta(html, "property", "og:description", page.description);
  html = setMeta(html, "property", "og:url", url);
  html = setMeta(html, "name", "twitter:title", page.title);
  html = setMeta(html, "name", "twitter:description", page.description);
  html = withBody(html, body(page));

  mkdirSync(join(dist, page.slug), { recursive: true });
  writeFileSync(join(dist, page.slug, "index.html"), html);
}

console.log(`prerender: wrote ${pages.length + 1} pages`);
