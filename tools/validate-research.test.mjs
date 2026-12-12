import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validateHypothesis, validateResearch } from './validate-research.mjs';

test('research records reject missing provenance, invalid dates and nonexistent plans', () => {
  const root = mkdtempSync(join(tmpdir(), 'oh-record-'));
  const folder = join(root, 'research/hypotheses');
  mkdirSync(folder, { recursive: true });
  writeFileSync(join(root, 'plan.md'), '# Analysis');
  const filename = join(folder, 'example.md');
  const record = { id: 'OH-0001', title: 'Question', description: 'A draft', date: '2026-12-12', updated: '2026-12-12', status: 'draft', confidence: 'low', kind: 'replication-refinement', analysis: '../../plan.md', tags: ['aging'], assumptions: ['A'], falsification: ['B'], sources: ['https://doi.org/10.1000/example'] };
  const serialize = value => `---\n${JSON.stringify(value)}\n---\n# Question\n\n## Scope\nProposed test.\n`;
  try {
    assert.equal(validateHypothesis(serialize(record), filename, root).id, 'OH-0001');
    assert.equal(validateHypothesis(serialize({ ...record, analysisStatus: 'completed', analysisOutcome: 'inconclusive', analysisResult: '../../plan.md' }), filename, root).analysisOutcome, 'inconclusive');
    for (const change of [
      { analysisStatus: 'unknown' },
      { analysisStatus: 'completed' },
      { analysisStatus: 'planned', analysisOutcome: 'inconclusive' },
      { analysisStatus: 'completed', analysisOutcome: 'proven', analysisResult: '../../plan.md' },
      { analysisStatus: 'completed', analysisOutcome: 'inconclusive', analysisResult: '../../missing.md' },
      { analysisStatus: 'completed', analysisOutcome: 'inconclusive', analysisResult: '../hypotheses' },
      { analysis: '../hypotheses' },
    ]) assert.throws(() => validateHypothesis(serialize({ ...record, ...change }), filename, root));
    for (const change of [{ sources: [] }, { date: '2026-02-30' }, { updated: '2025-01-01' }, { analysis: '../../missing.md' }, { status: 'proven' }, { falsification: [] }, { sources: ['http://example.com'] }]) {
      assert.throws(() => validateHypothesis(serialize({ ...record, ...change }), filename, root));
    }
    writeFileSync(filename, serialize(record));
    assert.equal(validateResearch(root), 1);
    writeFileSync(join(folder, 'duplicate.md'), serialize(record));
    assert.throws(() => validateResearch(root), /Duplicate hypothesis/);
  } finally { rmSync(root, { recursive: true, force: true }); }
});
