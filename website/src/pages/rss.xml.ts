import type { APIRoute } from 'astro';
import { allResearch, recordPath } from '../lib/content';
import { absoluteUrl, xmlEscape } from '../../lib/site.mjs';

export const GET: APIRoute = async () => {
  const records = await allResearch();
  const items = records.map(record => {
    const analysis = record.collection === 'hypotheses' ? ` Analysis status: ${record.data.analysisStatus}.${record.data.analysisOutcome ? ` Computational outcome: ${record.data.analysisOutcome.replaceAll('-', ' ')}.` : ''}`
      : record.collection === 'analyses' ? ` Recorded outcome: ${record.data.analysisOutcome.replaceAll('_', ' ')}. Evidence role: ${record.data.roleLabel}. ${record.data.scopeNote}` : '';
    const description = `${record.data.description} Editorial status: ${record.data.status}.${analysis} This record is not proof of biological validation.`;
    const url = xmlEscape(absoluteUrl(recordPath(record)));
    return `<item><title>${xmlEscape(`[${record.data.status}] ${record.data.title}`)}</title><link>${url}</link><guid isPermaLink="true">${url}</guid><pubDate>${new Date(`${record.data.updated}T00:00:00Z`).toUTCString()}</pubDate><description>${xmlEscape(description)}</description></item>`;
  }).join('\n');
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>OpenHypothesis research updates</title><link>${xmlEscape(absoluteUrl(''))}</link><description>New and updated research records, including explicitly labeled working drafts.</description><language>en</language><atom:link href="${xmlEscape(absoluteUrl('rss.xml'))}" rel="self" type="application/rss+xml"/>${items}</channel></rss>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
};
