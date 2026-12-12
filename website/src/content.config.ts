import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const date = z.string().regex(/^\d{4}-\d{2}-\d{2}$/).refine(value => {
  const parsed = new Date(`${value}T00:00:00Z`);
  return Number.isFinite(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
}, 'Expected a valid ISO calendar date');
const status = z.enum(['draft', 'reviewed', 'tested', 'superseded', 'rejected']);
const common = {
  title: z.string().min(1),
  description: z.string().min(1),
  date,
  updated: date,
  status,
  tags: z.array(z.string().min(1)).min(1),
  sources: z.array(z.url()).min(1),
};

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
    'A completed analysis requires an outcome and result link; unfinished analyses cannot claim a result'),
});

const literature = defineCollection({
  loader: glob({
    base: '../research/literature', pattern: '**/*.md',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
  }),
  schema: z.object({ ...common, id: z.string().regex(/^LM-\d{4}$/) }).strict()
    .refine(data => data.updated >= data.date, 'Update date precedes initial date'),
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

export const collections = { hypotheses, literature, methodology };
