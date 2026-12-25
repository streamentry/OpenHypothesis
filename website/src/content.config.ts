import { defineCollection } from 'astro:content';
import { glob, type Loader } from 'astro/loaders';
import { z } from 'astro/zod';
import { analysisReports, readAnalysisMetadata } from '../lib/analysis-reports.mjs';

const date = z.string().regex(/^\d{4}-\d{2}-\d{2}$/).refine(value => {
  const parsed = new Date(`${value}T00:00:00Z`);
  return Number.isFinite(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
}, 'Expected a valid ISO calendar date');
const status = z.enum(['draft', 'reviewed', 'tested', 'superseded', 'rejected']);
// Same rule as tools/validate-research.mjs; z.url() alone accepts any scheme.
const source = z.url().refine(value => {
  const url = URL.parse(value);
  return url?.protocol === 'https:' && !url.username && !url.password;
}, 'Sources require public HTTPS URLs without credentials');
const common = {
  title: z.string().min(1),
  description: z.string().min(1),
  date,
  updated: date,
  status,
  tags: z.array(z.string().min(1)).min(1),
  sources: z.array(source).min(1),
  // Link to the recorded human editorial review. tools/validate-research.mjs
  // checks that the file exists; this schema only requires the link.
  editorialReview: z.string().min(1).optional(),
};
const reviewGate = [
  (data: { status: string; editorialReview?: string }) => !['reviewed', 'tested'].includes(data.status) || Boolean(data.editorialReview),
  'A reviewed or tested record requires an editorialReview link',
] as const;

const hypotheses = defineCollection({
  loader: glob({
    base: '../research/hypotheses', pattern: '**/*.md',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
  }),
  schema: z.object({
    ...common,
    id: z.string().regex(/^OH-\d{4}$/),
    confidence: z.enum(['low', 'moderate', 'high']),
    kind: z.string().min(1),
    analysisStatus: z.enum(['not-started', 'planned', 'in-progress', 'infeasible', 'completed']).default('not-started'),
    analysisOutcome: z.enum(['conditional-support', 'contradiction', 'inconclusive']).optional(),
    analysisResult: z.string().min(1).optional(),
    assumptions: z.array(z.string().min(1)).min(1),
    falsification: z.array(z.string().min(1)).min(1),
    analysis: z.string().min(1),
  }).strict().refine(data => data.updated >= data.date, 'Update date precedes initial date')
    .refine(data => data.analysisStatus === 'completed'
      ? Boolean(data.analysisOutcome && data.analysisResult)
      : data.analysisOutcome === undefined && data.analysisResult === undefined,
    'A completed analysis requires an outcome and result link; unfinished analyses cannot claim a result')
    .refine(...reviewGate)
    .refine(data => data.status !== 'tested' || data.analysisStatus === 'completed', 'A tested record requires a completed analysis'),
});

const literature = defineCollection({
  loader: glob({
    base: '../research/literature', pattern: '**/*.md',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
  }),
  schema: z.object({ ...common, id: z.string().regex(/^LM-\d{4}$/) }).strict()
    .refine(data => data.updated >= data.date, 'Update date precedes initial date')
    .refine(...reviewGate),
});

const methodology = defineCollection({
  loader: glob({ base: '../docs', pattern: 'methodology.md' }),
  // This policy file has no frontmatter. Defaults describe its public route;
  // its canonical body remains exclusively in docs/methodology.md.
  schema: z.object({
    title: z.string().default('Research methodology'),
    description: z.string().default('How OpenHypothesis evaluates evidence, tests claims, documents AI assistance and preserves uncertainty.'),
  }).strict(),
});

const reportGlob = glob({
  base: '../research/analyses',
  pattern: analysisReports.map(report => report.sourcePath.replace('research/analyses/', '')),
  generateId: ({ entry }) => {
    const report = analysisReports.find(report => report.sourcePath === `research/analyses/${entry}`);
    if (!report) throw new Error(`Unregistered analysis report: ${entry}`);
    return report.slug;
  },
});

const reportLoader: Loader = {
  name: 'canonical-analysis-reports',
  async load(context) {
    const metadata = Object.fromEntries(analysisReports.map(report => [report.slug, readAnalysisMetadata(report.slug)]));
    // Use Astro's Markdown loader and source paths without modifying or copying
    // the canonical bodies. Include external metadata in cache invalidation.
    await reportGlob.load({
      ...context,
      generateDigest: data => context.generateDigest({ data, metadata }),
      parseData: props => {
        if (Object.keys(props.data).length) throw new Error(`Canonical report unexpectedly has frontmatter: ${props.filePath}`);
        return context.parseData({ ...props, data: { ...props.data, ...metadata[props.id] } });
      },
    });
  },
};

const analyses = defineCollection({
  loader: reportLoader,
  schema: z.object({
    ...common,
    id: z.string().regex(/^OH-\d{4}-[a-z0-9-]+$/),
    status: z.literal('draft'),
    analysisOutcome: z.enum(['inconclusive', 'analysis_infeasible', 'negative_relative_association', 'positive_relative_association',
      'equivalent_log2p1', 'equivalent_identity_caption_conflict', 'ambiguous_both_mappings', 'no_equivalence', 'input_gate_failed',
      'descriptive_check_infeasible', 'descriptive_sensitivity_family_incomplete',
      'uniformly_positive_descriptive_direction', 'uniformly_negative_descriptive_direction', 'mixed_or_numerically_zero_descriptive_direction']),
    evidenceRole: z.enum(['association_assessment', 'post_outcome_exploratory_diagnostic', 'post_outcome_source_audit', 'independent_age_collection_cohort_description']),
    roleLabel: z.string().min(1),
    scopeNote: z.string().min(1),
  }).strict().refine(data => data.updated >= data.date, 'Update date precedes initial date'),
});

export const collections = { hypotheses, literature, methodology, analyses };
