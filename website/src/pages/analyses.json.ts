import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { absoluteUrl, repositoryUrl } from '../../lib/site.mjs';
import { analysisReports, getAnalysisReport, reportFigures, readAnalysisCases } from '../../lib/analysis-reports.mjs';
import { recordPath, sourcePath } from '../lib/content';

export const GET: APIRoute = async () => {
  const records = await getCollection('analyses');
  const output = {
    schemaVersion: '1.0.0',
    project: 'OpenHypothesis',
    description: 'Executed computational reports. Editorial status, individual outcomes and evidence roles remain distinct; these records do not establish biological validation.',
    analyses: records.map(record => ({
      ...record.data,
      hypothesis: getAnalysisReport(record.id).hypothesis,
      url: absoluteUrl(recordPath(record)),
      source: repositoryUrl(sourcePath(record)),
      cases: readAnalysisCases(record.id).map(item => ({ ...item, source: repositoryUrl(item.source) })),
      relatedReports: analysisReports.filter(report => report.slug !== record.id).map(report => absoluteUrl(`analyses/${report.slug}/`)),
      figures: reportFigures(record.id).map(figure => ({ url: absoluteUrl(figure.route), source: repositoryUrl(figure.source), width: figure.width, height: figure.height })),
    })),
  };
  return new Response(JSON.stringify(output, null, 2) + '\n', { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
};
