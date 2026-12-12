import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { absoluteUrl, repositoryUrl, siteConfig } from '../../lib/site.mjs';
import { recordPath, sourcePath } from '../lib/content';
import { resolveRepositoryLink } from '../../lib/markdown.mjs';

export const GET: APIRoute = async () => {
  const records = (await getCollection('hypotheses')).sort((a, b) => a.data.id.localeCompare(b.data.id));
  const output = {
    schemaVersion: '1.0.0',
    project: 'OpenHypothesis',
    description: 'Working research records. Status and confidence do not establish biological validation.',
    hypotheses: records.map(record => ({
      ...record.data,
      url: absoluteUrl(recordPath(record)),
      source: repositoryUrl(sourcePath(record)),
      analysis: resolveRepositoryLink(record.data.analysis, sourcePath(record)),
      ...(record.data.analysisResult ? { analysisResult: new URL(resolveRepositoryLink(record.data.analysisResult, sourcePath(record)), siteConfig.site).href } : {}),
    })),
  };
  return new Response(JSON.stringify(output, null, 2) + '\n', { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};
