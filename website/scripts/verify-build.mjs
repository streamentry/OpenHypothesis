import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parse } from 'parse5';
import { absoluteUrl, readSiteConfig, isReviewed, repositoryUrl, xmlEscape } from '../lib/site.mjs';
import { analysisReport, analysisReports, readAnalysisCases, readAnalysisMetadata, reportFigures } from '../lib/analysis-reports.mjs';
import { repositoryRoot } from '../lib/markdown.mjs';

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
  const analysisCatalog = JSON.parse(readFileSync(path.join(root, 'analyses.json'), 'utf8'));
  assert.equal(analysisCatalog.schemaVersion, '1.0.0');
  assert.equal(analysisCatalog.analyses.length, analysisReports.length, 'Every registered canonical analysis report is discoverable');
  assert.equal(new Set(analysisCatalog.analyses.map(report => report.id)).size, analysisReports.length, 'Reports have distinct identifiers');
  assert.ok(readFileSync(path.join(root, 'analyses.json')).length < 32768, 'Analysis index remains compact; full result matrices are not embedded');
  assert.ok(!files.some(file => /\.(csv|tsv|xlsx|gz|parquet)$/.test(file) || path.basename(file) === 'results.json'), 'Raw inputs and full numerical exports are not deployed');
  const analysisIndex = pageByFile.get(localFile(new URL(absoluteUrl('analyses/', config))));
  for (const definition of analysisReports) {
    const report = analysisCatalog.analyses.find(report => report.id === definition.id);
    assert.ok(report, `Missing registered analysis: ${definition.id}`);
    assert.equal(report.url, absoluteUrl(`analyses/${definition.slug}/`, config));
    assert.equal(report.source, repositoryUrl(definition.sourcePath));
    assert.equal(report.status, 'draft', 'An executed report does not silently gain editorial approval');
    for (const [key, value] of Object.entries(readAnalysisMetadata(definition.slug))) assert.deepEqual(report[key], value, `Report metadata: ${definition.id}/${key}`);
    assert.ok(analysisIndex.nodes.some(node => node.tagName === 'a' && new URL(attributes(node).href || '#', analysisIndex.canonical).href === report.url), 'Report is linked from the analyses index');
    for (const artifact of definition.artifacts) assert.ok(existsSync(path.join(repositoryRoot, artifact.path)), `Supporting artifact exists: ${artifact.path}`);
    const reportPage = pageByFile.get(localFile(new URL(report.url)));
    assert.ok(reportPage, 'Analysis report has a generated HTML page');
    assert.match(reportPage.robots, /noindex/, 'Draft report stays noindex');
    const schema = JSON.parse(textOf(reportPage.nodes.find(node => node.tagName === 'script' && attributes(node).type === 'application/ld+json')));
    assert.equal(schema.identifier, definition.id, 'Article structured data identifies this report');
    assert.equal(schema.isBasedOn, report.source, 'Article structured data points to this canonical source');
    const boundary = reportPage.nodes.find(node => attributes(node)['data-evidence-boundary'] === report.evidenceRole);
    assert.ok(boundary && textOf(boundary).includes(report.scopeNote), 'Evidence scope is visible next to the draft status');
    const canonicalBody = reportPage.nodes.find(node => attributes(node)['data-canonical-report'] === definition.sourcePath);
    assert.ok(canonicalBody && textOf(canonicalBody).length > 3000, 'Canonical scientific report is rendered in full');
    const sourceHeadings = [...readFileSync(path.join(repositoryRoot, definition.sourcePath), 'utf8').matchAll(/^## (.+)$/gm)].map(match => match[1]);
    const renderedHeadings = allNodes(canonicalBody).filter(node => node.tagName === 'h2').map(textOf);
    assert.deepEqual(renderedHeadings, sourceHeadings, 'Every canonical report section is preserved');
    const expectedRelated = analysisReports.filter(item => item.slug !== definition.slug).map(item => absoluteUrl(`analyses/${item.slug}/`, config));
    assert.deepEqual(report.relatedReports, expectedRelated, 'Discovery links distinguish connected reports');
    for (const url of expectedRelated) assert.ok(reportPage.nodes.some(node => node.tagName === 'a' && new URL(attributes(node).href || '#', report.url).href === url), 'Contextual report link is local and visible');
    const expectedCases = readAnalysisCases(definition.slug);
    const displayedCases = reportPage.nodes.filter(node => attributes(node)['data-analysis-case']);
    assert.equal(displayedCases.length, expectedCases.length, 'Each separate recorded outcome is displayed once in the overview');
    assert.deepEqual(report.cases, expectedCases.map(item => ({ ...item, source: repositoryUrl(item.source) })), 'Analysis discovery preserves saved outcomes and evidence roles');
    for (const item of expectedCases) {
      const node = displayedCases.find(node => attributes(node)['data-analysis-case'] === item.id);
      assert.ok(node, `Missing outcome ${item.id}`);
      assert.equal(attributes(node)['data-outcome'], item.outcome);
      assert.equal(attributes(node)['data-evidence-role'], item.role);
      assert.ok(textOf(node).includes(item.outcomeLabel), 'Visible result matches the saved decision');
      const caseNodes = allNodes(node);
      if (item.sampleCount) assert.ok(textOf(node).includes(`${item.sampleCount} animals`), 'Animal count matches recorded data');
      if (item.confirmatoryEvidence === false) {
        const boundaryKind = item.role === 'independent_age_collection_cohort_description' ? 'descriptive' : 'exploratory';
        assert.ok(caseNodes.some(node => attributes(node)['data-case-limit'] === boundaryKind), 'Nonconfirmatory qualification remains visible');
      }
      if (item.descriptiveModels) {
        assert.equal(item.strictCohortScreenPassed, false, 'Strict screen failure remains recorded');
        assert.equal(item.ageCollectionDaySeparable, false, 'Age and day are not identified separately');
        assert.equal(item.inferentialIntervalsOrPValues, false, 'Descriptive results have no inferential intervals');
        assert.ok(!caseNodes.some(node => attributes(node)['data-interval-lower'] || attributes(node)['data-interval-upper']), 'No inferential interval is invented for the descriptive models');
        const completion = caseNodes.find(node => attributes(node)['data-model-completion'] !== undefined);
        assert.ok(completion && textOf(completion).includes(`${item.completedModelFits}/${item.expectedModelFits}`), 'Actual completed fits remain visible');
        if (item.inputFailureReason) assert.ok(caseNodes.some(node => 'data-input-failure' in attributes(node) && textOf(node).includes(item.inputFailureReason)), 'The recorded input failure is shown');
        for (const model of item.descriptiveModels) {
          const displayed = caseNodes.find(node => attributes(node)['data-descriptive-model'] === model.id);
          assert.ok(displayed, 'Both fixed descriptive models remain visible');
          for (const [attribute, value] of [['data-point-estimate', model.estimate], ['data-deletion-minimum', model.deletionMinimum], ['data-deletion-maximum', model.deletionMaximum]]) {
            assert.equal(attributes(displayed)[attribute], value === null ? 'unavailable' : String(value), 'Descriptive estimates and deletion ranges match saved values');
          }
          assert.ok(textOf(displayed).includes(`${model.deletionFits}/6 fits`), 'Missing deletion fits cannot disappear from the overview');
        }
      }
      if (item.measurementProvisional) assert.ok(caseNodes.some(node => attributes(node)['data-case-limit'] === 'measurement-provisional'), 'Measurement qualification remains visible');
      if (item.primaryAgeCoefficient) {
        const primary = caseNodes.find(node => attributes(node)['data-primary-estimate']);
        const coefficient = item.primaryAgeCoefficient;
        assert.equal(Number(attributes(primary)['data-primary-estimate']), coefficient.estimate);
        assert.equal(Number(attributes(primary)['data-interval-lower']), coefficient.interval_lower);
        assert.equal(Number(attributes(primary)['data-interval-upper']), coefficient.interval_upper);
        assert.ok(textOf(primary).includes(coefficient.estimate.toFixed(6)) && textOf(primary).includes(coefficient.interval_lower.toFixed(6)) && textOf(primary).includes(coefficient.interval_upper.toFixed(6)), 'Visible diagnostic estimate and interval match saved values');
        assert.ok(textOf(primary).includes(`${item.sensitivityIntervalsIncludingZero.length} of ${item.sensitivityFits}`), 'Overview retains intervals crossing zero');
      }
      if (item.comparisons) {
        assert.ok(textOf(node).includes(`${new Intl.NumberFormat('en').format(item.cellCount)} matrix cells`), 'Audit counts comparison cells, not independent animals');
        for (const comparison of item.comparisons) {
          const mapping = caseNodes.find(node => attributes(node)['data-comparison'] === comparison.mapping);
          assert.ok(mapping, 'Each frozen representation comparison is shown');
          assert.equal(attributes(mapping)['data-every-cell-passes'], String(comparison.everyCellPasses));
          assert.equal(Number(attributes(mapping)['data-cells-outside-tolerance']), comparison.cellsOutsideTolerance);
          assert.ok(textOf(mapping).includes(new Intl.NumberFormat('en').format(comparison.cellsOutsideTolerance)), 'Visible mismatch count matches saved output');
        }
      }
    }
    const expectedFigures = reportFigures(definition.slug);
    assert.equal(reportPage.nodes.filter(node => node.tagName === 'figure').length, expectedFigures.length, 'Only this report’s registered original figures are rendered');
    assert.deepEqual(report.figures, expectedFigures.map(figure => ({ url: absoluteUrl(figure.route, config), source: repositoryUrl(figure.source), width: figure.width, height: figure.height })), 'JSON figure metadata matches this report');
    for (const figure of expectedFigures) {
      const url = absoluteUrl(figure.route, config);
      const image = reportPage.nodes.find(node => node.tagName === 'img' && new URL(attributes(node).src, report.url).href === url);
      assert.ok(image && attributes(image).alt.trim(), `Accessible report figure: ${figure.route}`);
      assert.equal(Number(attributes(image).width), figure.width);
      assert.equal(Number(attributes(image).height), figure.height);
      assert.equal(attributes(image).loading, 'lazy');
      const bytes = readFileSync(localFile(new URL(url)));
      assert.ok(bytes.equals(readFileSync(path.join(repositoryRoot, figure.source))), 'Served figure is byte-identical to its canonical source');
      assert.ok(reportPage.nodes.some(node => node.tagName === 'a' && new URL(attributes(node).href || '#', report.url).href === url), 'Original figure opens at full size');
    }
  }
  const catalog = JSON.parse(readFileSync(path.join(root, 'hypotheses.json'), 'utf8'));
  assert.equal(catalog.schemaVersion, '1.0.0');
  assert.ok(catalog.hypotheses.length > 0);
  for (const entry of catalog.hypotheses) {
    assert.ok(entry.status && entry.confidence && entry.analysisStatus && entry.falsification.length && entry.sources.length);
    assert.ok(existsSync(localFile(new URL(entry.url))));
    if (entry.analysisStatus === 'completed') {
      assert.ok(['conditional-support', 'contradiction', 'inconclusive'].includes(entry.analysisOutcome), 'Completed analysis has a bounded outcome');
      const localReport = analysisCatalog.analyses.find(report => report.hypothesis === entry.id && report.id === analysisReport.id);
      if (localReport) assert.equal(entry.analysisResult, localReport.url, 'Completed result links to its local auditable report');
      else assert.match(entry.analysisResult, /^https:\/\/github\.com\/streamentry\/OpenHypothesis\/blob\/main\/research\/analyses\//, 'Other completed results link to their auditable source');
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
  for (const report of analysisCatalog.analyses) {
    const item = [...rss.matchAll(/<item>([\s\S]*?)<\/item>/g)].map(match => match[1]).find(item => item.includes(`<link>${xmlEscape(report.url)}</link>`));
    assert.ok(item, 'RSS includes every canonical analysis report route');
    assert.ok(item.includes(xmlEscape(report.roleLabel)) && item.includes(xmlEscape(report.scopeNote)), 'RSS preserves evidence role and limits');
  }
  const sitemap = readFileSync(path.join(root, 'sitemap.xml'), 'utf8');
  const locations = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1].replaceAll('&amp;', '&'));
  if (config.preview) assert.equal(locations.length, 0, 'Preview sitemap advertises no indexable pages');
  else assert.ok(locations.length >= 5);
  for (const location of locations) {
    const page = pageByFile.get(localFile(new URL(location)));
    assert.ok(page && !page.robots.includes('noindex'), `Sitemap must exclude noindex pages: ${location}`);
  }
  for (const report of analysisCatalog.analyses) assert.ok(!locations.includes(report.url), 'Every draft analysis report is excluded from the sitemap');
  const robots = readFileSync(path.join(root, 'robots.txt'), 'utf8');
  if (config.preview) assert.match(robots, /Disallow: \/\n/);
  else assert.ok(robots.includes(`Sitemap: ${absoluteUrl('sitemap.xml', config)}`));
  console.log(`Verified ${pages.length} pages, source links, metadata, draft status, JSON, RSS, sitemap and ${config.preview ? 'preview noindex' : 'public base path'} (${config.base}).`);
  return pages.length;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) verifyBuild(process.argv[2]);
