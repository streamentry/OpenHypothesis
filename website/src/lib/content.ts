import { getCollection, type CollectionEntry } from 'astro:content';
import { absoluteUrl, repositoryUrl } from '../../lib/site.mjs';
import { getAnalysisReport } from '../../lib/analysis-reports.mjs';

export type Hypothesis = CollectionEntry<'hypotheses'>;
export type Literature = CollectionEntry<'literature'>;
export type Analysis = CollectionEntry<'analyses'>;
export type ResearchRecord = Hypothesis | Literature | Analysis;

export function recordPath(record: ResearchRecord): string {
  return `${record.collection}/${record.id}/`;
}

export function sourcePath(record: ResearchRecord): string {
  if (record.collection === 'analyses') return getAnalysisReport(record.id).sourcePath;
  return `research/${record.collection}/${record.id}.md`;
}

export function formatDate(value: string): string {
  return new Intl.DateTimeFormat('en', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' }).format(new Date(`${value}T00:00:00Z`));
}

export async function allResearch(): Promise<ResearchRecord[]> {
  const [hypotheses, literature, analyses] = await Promise.all([getCollection('hypotheses'), getCollection('literature'), getCollection('analyses')]);
  return [...hypotheses, ...literature, ...analyses].sort((a, b) => b.data.updated.localeCompare(a.data.updated) || a.data.id.localeCompare(b.data.id));
}

export function articleData(record: ResearchRecord) {
  return {
    '@context': 'https://schema.org',
    '@type': 'Article',
    headline: record.data.title,
    description: record.data.description,
    identifier: record.data.id,
    datePublished: record.data.date,
    dateModified: record.data.updated,
    creativeWorkStatus: record.data.status,
    mainEntityOfPage: absoluteUrl(recordPath(record)),
    url: absoluteUrl(recordPath(record)),
    author: { '@type': 'Organization', name: 'OpenHypothesis contributors' },
    publisher: { '@type': 'Organization', name: 'OpenHypothesis', url: absoluteUrl('') },
    citation: record.data.sources,
    isBasedOn: repositoryUrl(sourcePath(record)),
    keywords: record.data.tags.join(', '),
    inLanguage: 'en',
  };
}
