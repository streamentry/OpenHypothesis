import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'parse5';
import { absoluteUrl, readSiteConfig, isReviewed } from '../lib/site.mjs';

export function verifyBuild(directory = 'dist', config = readSiteConfig()) {
  const root = path.resolve(directory);
  const walk = folder => readdirSync(folder, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? walk(path.join(folder, entry.name)) : [path.join(folder, entry.name)]);
  const files = walk(root);
  const pages = files.filter(file => file.endsWith('.html'));
  assert.ok(pages.length >= 6, 'Expected the core static pages');
  const pageByFile = new Map();
  const titles = new Set();
  const descriptions = new Set();
  const canonicals = new Set();
  const allNodes = node => [node, ...(node.childNodes ?? []).flatMap(allNodes)];
  const attributes = node => Object.fromEntries((node.attrs ?? []).map(attr => [attr.name, attr.value]));
  const textOf = node => (node.value ?? '') + (node.childNodes ?? []).map(textOf).join('');
  const metadata = (nodes, name, property = false) => nodes.filter(node => node.tagName === 'meta' && attributes(node)[property ? 'property' : 'name'] === name);

  for (const file of pages) {
    const nodes = allNodes(parse(readFileSync(file, 'utf8')));
    const html = nodes.find(node => node.tagName === 'html');
    assert.equal(attributes(html).lang, 'en', `${file}: language`);
    const titleNodes = nodes.filter(node => node.tagName === 'title');
    assert.equal(titleNodes.length, 1, `${file}: one title`);
    const title = textOf(titleNodes[0]);
    assert.ok(title.trim() && !titles.has(title), `${file}: nonempty unique title`);
    titles.add(title);
    const descriptionNodes = metadata(nodes, 'description');
    assert.equal(descriptionNodes.length, 1, `${file}: one description`);
    const description = attributes(descriptionNodes[0]).content;
    assert.ok(description.trim() && !descriptions.has(description), `${file}: unique description`);
    descriptions.add(description);
    assert.equal(nodes.filter(node => node.tagName === 'h1').length, 1, `${file}: one H1`);
    let previousHeading = 0;
    for (const node of nodes.filter(node => /^h[1-6]$/.test(node.tagName ?? ''))) {
      const level = Number(node.tagName.slice(1));
      assert.ok(level <= previousHeading + 1, `${file}: heading hierarchy skips a level`);
      previousHeading = level;
    }
    assert.ok(nodes.some(node => node.tagName === 'main' && attributes(node).id === 'main-content'), `${file}: main landmark`);
    assert.ok(nodes.some(node => node.tagName === 'a' && attributes(node).href === '#main-content'), `${file}: skip link`);

    const canonicalNodes = nodes.filter(node => node.tagName === 'link' && attributes(node).rel === 'canonical');
    assert.equal(canonicalNodes.length, 1, `${file}: one canonical`);
    const canonical = attributes(canonicalNodes[0]).href;
    const relative = path.relative(root, file).split(path.sep).join('/').replace(/index\.html$/, '');
    assert.equal(canonical, absoluteUrl(relative, config), `${file}: correct canonical prefix`);
    assert.ok(!canonicals.has(canonical), `${file}: unique canonical`);
    canonicals.add(canonical);
    assert.equal(attributes(metadata(nodes, 'og:url', true)[0]).content, canonical, `${file}: OG URL`);
    assert.equal(attributes(metadata(nodes, 'og:title', true)[0]).content, title, `${file}: OG title`);
    assert.equal(attributes(metadata(nodes, 'twitter:card')[0]).content, 'summary_large_image', `${file}: social card`);
    const image = attributes(metadata(nodes, 'og:image', true)[0]).content;
    assert.equal(image, absoluteUrl('og-default.png', config), `${file}: OG image`);
    const schemas = nodes.filter(node => node.tagName === 'script' && attributes(node).type === 'application/ld+json');
    assert.equal(schemas.length, 1, `${file}: structured data`);
    const schema = JSON.parse(textOf(schemas[0]));
    assert.equal(schema['@context'], 'https://schema.org');
    assert.equal(schema.url, canonical);
    assert.equal(nodes.filter(node => node.tagName === 'script' && attributes(node).type !== 'application/ld+json').length, 0, `${file}: no client JS`);
    const robots = attributes(metadata(nodes, 'robots')[0]).content;
    if (config.preview || relative === '404.html' || (schema.creativeWorkStatus && !isReviewed(schema.creativeWorkStatus))) {
      assert.match(robots, /noindex/, `${file}: unreviewed/preview noindex`);
    } else assert.equal(robots, 'index, follow', `${file}: public page indexing`);
    const ids = nodes.map(node => attributes(node).id).filter(Boolean);
    assert.equal(new Set(ids).size, ids.length, `${file}: unique element IDs`);
    pageByFile.set(file, { nodes, canonical, ids: new Set(ids), robots });
  }

  function localFile(url) {
    assert.ok(url.pathname.startsWith(config.base), `Internal URL omits BASE_PATH: ${url}`);
    const relative = decodeURIComponent(url.pathname.slice(config.base.length));
    const target = path.resolve(root, relative || '.');
    assert.ok(target === root || target.startsWith(root + path.sep), `URL escapes output: ${url}`);
    if (existsSync(target) && statSync(target).isFile()) return target;
    return path.join(target, 'index.html');
  }
  for (const [file, page] of pageByFile) {
    for (const node of page.nodes) {
      const attrs = attributes(node);
      const raw = attrs.href ?? attrs.src;
      if (!raw || /^(mailto:|tel:|data:)/.test(raw)) continue;
      const url = new URL(raw, page.canonical);
      assert.ok(['https:', 'http:'].includes(url.protocol), `${file}: unexpected link protocol`);
      if (url.origin !== config.site) continue;
      const target = localFile(url);
      assert.ok(existsSync(target), `${file}: missing internal target ${raw}`);
      if (url.hash && pageByFile.has(target)) assert.ok(pageByFile.get(target).ids.has(decodeURIComponent(url.hash.slice(1))), `${file}: broken anchor ${raw}`);
    }
  }

  const png = readFileSync(path.join(root, 'og-default.png'));
  assert.equal(png.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', 'Valid PNG social card');
  assert.equal(png.readUInt32BE(16), 1200);
  assert.equal(png.readUInt32BE(20), 630);
  const catalog = JSON.parse(readFileSync(path.join(root, 'hypotheses.json'), 'utf8'));
  assert.equal(catalog.schemaVersion, '1.0.0');
  assert.ok(catalog.hypotheses.length > 0);
  for (const entry of catalog.hypotheses) {
    assert.ok(entry.status && entry.confidence && entry.analysisStatus && entry.falsification.length && entry.sources.length);
    assert.ok(existsSync(localFile(new URL(entry.url))));
    if (entry.analysisStatus === 'completed') {
      assert.ok(['conditional-support', 'contradiction', 'inconclusive'].includes(entry.analysisOutcome), 'Completed analysis has a bounded outcome');
      assert.match(entry.analysisResult, /^https:\/\/github\.com\/streamentry\/OpenHypothesis\/blob\/main\/research\/analyses\//, 'Completed result links to its auditable report');
      const page = readFileSync(localFile(new URL(entry.url)), 'utf8');
      assert.ok(page.includes(`Computational result: ${entry.analysisOutcome.replaceAll('-', ' ')}`), 'Result is visible apart from editorial status');
    }
    if (entry.id === 'OH-0001') {
      assert.equal(entry.status, 'draft');
      assert.equal(entry.analysisStatus, 'infeasible');
      const page = readFileSync(localFile(new URL(entry.url)), 'utf8');
      assert.match(page, /Analysis stopped at the feasibility check/);
    }
  }
  const rss = readFileSync(path.join(root, 'rss.xml'), 'utf8');
  assert.match(rss, /<rss version="2\.0"/);
  assert.ok((rss.match(/<item>/g) ?? []).length > 0, 'Feed contains research records');
  for (const match of rss.matchAll(/<link>([^<]+)<\/link>/g)) assert.ok(existsSync(localFile(new URL(match[1].replaceAll('&amp;', '&')))), `Feed link ${match[1]}`);
  assert.match(rss, /\[draft\]/, 'Draft feed items explicitly labeled');
  const sitemap = readFileSync(path.join(root, 'sitemap.xml'), 'utf8');
  const locations = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1].replaceAll('&amp;', '&'));
  if (config.preview) assert.equal(locations.length, 0, 'Preview sitemap advertises no indexable pages');
  else assert.ok(locations.length >= 5);
  for (const location of locations) {
    const page = pageByFile.get(localFile(new URL(location)));
    assert.ok(page && !page.robots.includes('noindex'), `Sitemap must exclude noindex pages: ${location}`);
  }
  const robots = readFileSync(path.join(root, 'robots.txt'), 'utf8');
  if (config.preview) assert.match(robots, /Disallow: \/\n/);
  else assert.ok(robots.includes(`Sitemap: ${absoluteUrl('sitemap.xml', config)}`));
  console.log(`Verified ${pages.length} pages, source links, metadata, draft status, JSON, RSS, sitemap and ${config.preview ? 'preview noindex' : 'public base path'} (${config.base}).`);
  return pages.length;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) verifyBuild(process.argv[2]);
