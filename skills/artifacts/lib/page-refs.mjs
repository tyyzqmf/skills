// The relative refs an html or md page loads. Pure, no imports: the watcher (refs.mjs) and the site (web/app.mjs,
// which hides what a 禁止AI读取 page shows from crawlers) both use it; `artifacts deploy` copies it into the web zip.
// Pages bigger than this are not read for refs. Every quantifier below is bounded, so a page full of
// unclosed `src="` or `![` costs at most READ_MAX x 1000 steps, not READ_MAX squared.
export const READ_MAX = 5 * 1024 * 1024;
const Q = (cls) => `${cls}{0,1000}`;
const VALUE = `\\s{0,100}=\\s{0,100}(?:"(${Q('[^"]')})"|'(${Q("[^']")})'|(${Q("[^\\s\"'>]")}))`;
const ATTR = new RegExp(`\\b(?:src|poster|data)${VALUE}`, "gi");
const SVG_IMAGE = new RegExp(`<image\\b${Q("[^<>]")}?\\bhref${VALUE}`, "gi"); // <image href> and xlink:href
const SRCSET = new RegExp(`\\bsrcset\\s{0,100}=\\s{0,100}(?:"(${Q('[^"]')})"|'(${Q("[^']")})')`, "gi");
const CSS_URL = new RegExp(`url\\(\\s{0,100}(?:"(${Q('[^"]')})"|'(${Q("[^']")})'|(${Q("[^()\\s\"']")}))\\s{0,100}\\)`, "gi");
const MD_IMAGE = new RegExp(`!\\[${Q("[^[\\]\\n]")}\\]\\(\\s{0,100}(?:<(${Q("[^>\\n]")})>|(${Q("[^)\\s]")}))`, "g"); // ![alt](ref)
const MD_REF_IMAGE = new RegExp(`!\\[(${Q("[^[\\]\\n]")})\\]\\[(${Q("[^\\]\\n]")})\\]`, "g"); // ![alt][id]
const MD_DEF = new RegExp(`^ {0,3}\\[(${Q("[^\\]\\n]")})\\]:[ \\t]*<?(${Q("[^\\s>]")})`, "gm"); // [id]: ref

const first = (m) => m.slice(1).find((g) => g !== undefined);

/** The relative refs a page's text loads, as written (no scheme, not rooted, not a bare #anchor). */
export function refsIn(text, type) {
  const out = [];
  for (const re of [ATTR, SVG_IMAGE, CSS_URL]) for (const m of text.matchAll(re)) out.push(first(m));
  for (const m of text.matchAll(SRCSET)) for (const c of first(m).split(",")) out.push(c.trim().split(/\s+/)[0]);
  if (type === "md") {
    for (const m of text.matchAll(MD_IMAGE)) out.push(first(m));
    const defs = new Map([...text.matchAll(MD_DEF)].map((m) => [m[1].trim().toLowerCase(), m[2]]));
    for (const m of text.matchAll(MD_REF_IMAGE)) out.push(defs.get((m[2] || m[1]).trim().toLowerCase()));
  }
  return out.map((r) => r?.replaceAll("&amp;", "&").trim()).filter((r) => r && !/^(?:[a-z][a-z0-9+.-]*:|[/#?])/i.test(r));
}
