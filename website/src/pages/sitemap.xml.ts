import type { APIRoute } from 'astro';
import { allResearch, recordPath } from '../lib/content';
import { absoluteUrl, isReviewed, siteConfig, xmlEscape } from '../../lib/site.mjs';

export const GET: APIRoute = async () => {
  const pages: { path: string; updated?: string }[] = siteConfig.preview ? [] : [
    { path: '' }, { path: 'hypotheses/' }, { path: 'analyses/' }, { path: 'literature/' }, { path: 'methodology/' }, { path: 'about/' },
    ...(await allResearch()).filter(record => isReviewed(record.data.status)).map(record => ({ path: recordPath(record), updated: record.data.updated })),
  ];
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${pages.map(page => `<url><loc>${xmlEscape(absoluteUrl(page.path))}</loc>${page.updated ? `<lastmod>${page.updated}</lastmod>` : ''}</url>`).join('')}</urlset>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
