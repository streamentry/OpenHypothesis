import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { repositoryUrl, siteConfig, withBase } from './site.mjs';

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
      if (['link', 'definition'].includes(node.type) && typeof node.url === 'string') {
        if (!source && !/^(?:[a-z][a-z\d+.-]*:|#|\/\/)/i.test(node.url)) throw new Error('Markdown source path missing for a relative link.');
        node.url = resolveSourceLink(node.url, source);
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
