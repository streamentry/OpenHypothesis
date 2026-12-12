export const SITE_NAME = 'OpenHypothesis';
export const REPOSITORY = 'https://github.com/streamentry/OpenHypothesis';
export const SITE_DESCRIPTION = 'Open, AI-assisted research in biology and aging, with traceable evidence, explicit uncertainty and testable hypotheses.';

/** A single origin and base-path contract for HTML, Markdown links and feeds. */
export function readSiteConfig(env = process.env) {
  const configured = (env.SITE_URL ?? '').trim();
  let site;
  try { site = new URL(configured || 'http://localhost:4321'); }
  catch { throw new Error('SITE_URL must be an absolute http(s) origin.'); }
  if (!['https:', 'http:'].includes(site.protocol) || site.username || site.password || site.search || site.hash || site.pathname !== '/') {
    throw new Error('SITE_URL must contain only an http(s) origin; set a deployment path with BASE_PATH.');
  }
  const rawBase = (env.BASE_PATH ?? '/').trim();
  if (!rawBase.startsWith('/') || rawBase.includes('//') || /[?#\\\s%]/.test(rawBase) || rawBase.split('/').some(part => part === '..' || part === '.')) {
    throw new Error('BASE_PATH must be an absolute URL path without traversal, query, whitespace or encoded segments.');
  }
  const base = rawBase === '/' ? '/' : `/${rawBase.replace(/^\/+|\/+$/g, '')}/`;
  const local = ['localhost', '127.0.0.1', '[::1]', '0.0.0.0'].includes(site.hostname) || site.hostname.endsWith('.localhost');
  if (configured && !local && site.protocol !== 'https:') throw new Error('A public SITE_URL must use https.');
  return Object.freeze({ site: site.origin, base, preview: !configured || local });
}

export const siteConfig = readSiteConfig();

/** @param {string} path @param {{base: string}} config */
export function withBase(path = '', config = siteConfig) {
  if (/^[a-z][a-z\d+.-]*:/i.test(path) || path.startsWith('//')) throw new Error('Expected a site-relative path.');
  return config.base + path.replace(/^\/+/, '');
}

/** @param {string} path @param {{site: string, base: string}} config */
export function absoluteUrl(path = '', config = siteConfig) {
  return new URL(withBase(path, config), config.site).href;
}

/** @param {string} path */
export function repositoryUrl(path) {
  return `${REPOSITORY}/blob/main/${path.split('/').map(encodeURIComponent).join('/')}`;
}

/** @param {string} status */
export function isReviewed(status) {
  return ['reviewed', 'tested'].includes(status);
}

/** @param {string} value */
export function xmlEscape(value) {
  return String(value).replace(/[<>&"']/g, character => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&apos;' })[character]);
}
