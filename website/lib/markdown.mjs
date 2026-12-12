import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { repositoryUrl, siteConfig, withBase } from './site.mjs';
import { analysisReports, analysisFigures } from './analysis-reports.mjs';

export const repositoryRoot = fileURLToPath(new URL('../../', import.meta.url));

/** Pure repository-relative mapping, also safe inside bundled page renderers. */
export function resolveRepositoryLink(href, sourceRepoPath, config = siteConfig) {
  if (!href || href.startsWith('#') || /^[a-z][a-z\d+.-]*:/i.test(href) || href.startsWith('//')) return href;
  const match = href.match(/^([^?#]*)([?#].*)?$/);
  const target = decodeURIComponent(match?.[1] ?? href);
  const suffix = match?.[2] ?? '';
  const relative = path.posix.normalize(target.startsWith('/') ? target.slice(1) : path.posix.join(path.posix.dirname(sourceRepoPath), target));
  if (relative === '..' || relative.startsWith('../') || path.posix.isAbsolute(relative)) throw new Error(`Markdown link escapes repository: ${href}`);
  const article = relative.match(/^research\/(hypotheses|literature)\/(.+)\.md$/);
  if (article) return withBase(`${article[1]}/${article[2]}/`, config) + suffix;
  const report = analysisReports.find(item => item.sourcePath === relative);
  if (report) return withBase(`analyses/${report.slug}/`, config) + suffix;
  const figure = analysisFigures.find(item => item.source === relative);
  if (figure) return withBase(figure.route, config) + suffix;
  if (relative === 'docs/methodology.md') return withBase('methodology/', config) + suffix;
  return repositoryUrl(relative) + suffix;
}

/** Resolve canonical Markdown links without duplicating research content. */
export function resolveSourceLink(href, sourceFile, config = siteConfig) {
  if (!href || href.startsWith('#') || /^[a-z][a-z\d+.-]*:/i.test(href) || href.startsWith('//')) return href;
  const match = href.match(/^([^?#]*)([?#].*)?$/);
  const target = decodeURIComponent(match?.[1] ?? href);
  const absolute = path.resolve(target.startsWith('/') ? repositoryRoot : path.dirname(sourceFile), target.replace(/^\//, ''));
  const relative = path.relative(repositoryRoot, absolute).split(path.sep).join('/');
  if (relative.startsWith('../') || path.isAbsolute(relative)) throw new Error(`Markdown link escapes repository: ${href}`);
  if (!existsSync(absolute)) throw new Error(`Broken Markdown source link in ${sourceFile}: ${href}`);
  return resolveRepositoryLink(href, path.relative(repositoryRoot, sourceFile).split(path.sep).join('/'), config);
}

export function remarkResearchLinks() {
  return (tree, file) => {
    // The page layout supplies the one document title, while the repository keeps its H1.
    const firstHeading = tree.children.findIndex(node => node.type === 'heading' && node.depth === 1);
    if (firstHeading >= 0) tree.children.splice(firstHeading, 1);
    const source = file.path && path.resolve(file.path);
    function visit(node) {
      if (['link', 'definition', 'image'].includes(node.type) && typeof node.url === 'string') {
        if (!source && !/^(?:[a-z][a-z\d+.-]*:|#|\/\/)/i.test(node.url)) throw new Error('Markdown source path missing for a relative link.');
        node.url = resolveSourceLink(node.url, source);
        if (node.type === 'image') {
          const figure = analysisFigures.find(item => withBase(item.route) === node.url);
          if (figure) node.data = { ...node.data, hProperties: { ...node.data?.hProperties, width: figure.width, height: figure.height, loading: 'lazy', decoding: 'async' } };
        }
      }
      for (const child of node.children ?? []) visit(child);
    }
    visit(tree);
  };
}

export function rehypeAccessibleTables() {
  return tree => {
    function visit(node) {
      if (!node.children) return;
      node.children = node.children.map(child => {
        if (child.type === 'element' && child.tagName === 'table') {
          return { type: 'element', tagName: 'div', properties: { className: ['table-wrap'], tabIndex: 0, role: 'region', ariaLabel: 'Scrollable research table' }, children: [child] };
        }
        visit(child);
        return child;
      });
    }
    visit(tree);
  };
}

/** Keep the original PNG intact and make its detailed labels available at full size. */
export function rehypeResearchFigures() {
  const routes = new Set(analysisFigures.map(item => withBase(item.route)));
  return tree => {
    function visit(node) {
      if (!node.children) return;
      node.children = node.children.map(child => {
        if (child.type === 'element' && child.tagName === 'p' && child.children.length === 1) {
          const image = child.children[0];
          if (image.type === 'element' && image.tagName === 'img' && routes.has(image.properties?.src)) {
            return { type: 'element', tagName: 'figure', properties: { className: ['research-figure'] }, children: [
              { type: 'element', tagName: 'a', properties: { href: image.properties.src, ariaLabel: `Open full-size figure: ${image.properties.alt}` }, children: [image] },
              { type: 'element', tagName: 'figcaption', properties: {}, children: [
                { type: 'element', tagName: 'a', properties: { href: image.properties.src }, children: [{ type: 'text', value: 'Open full-size figure' }] },
                { type: 'text', value: ' · Original figure, CC BY 4.0. Numerical outputs are linked in the report.' },
              ] },
            ] };
          }
        }
        visit(child);
        return child;
      });
    }
    visit(tree);
  };
}
