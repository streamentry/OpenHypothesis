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

test('a record leaves draft only with a linked editorial review record, and tested needs a completed analysis', () => {
  const root = mkdtempSync(join(tmpdir(), 'oh-review-'));
  const folder = join(root, 'research/hypotheses');
  const literature = join(root, 'research/literature');
  mkdirSync(folder, { recursive: true });
  mkdirSync(literature, { recursive: true });
  writeFileSync(join(root, 'plan.md'), '# Analysis');
  writeFileSync(join(root, 'review.md'), '# Editorial review');
  const filename = join(folder, 'example.md');
  const record = { id: 'OH-0001', title: 'Question', description: 'A draft', date: '2026-12-12', updated: '2026-12-12', status: 'draft', confidence: 'low', kind: 'replication-refinement', analysis: '../../plan.md', tags: ['aging'], assumptions: ['A'], falsification: ['B'], sources: ['https://doi.org/10.1000/example'] };
  const completed = { analysisStatus: 'completed', analysisOutcome: 'inconclusive', analysisResult: '../../plan.md' };
  const map = { id: 'LM-0001', title: 'Map', description: 'A map', date: '2026-12-12', updated: '2026-12-12', status: 'draft', tags: ['aging'], sources: ['https://doi.org/10.1000/example'] };
  const serialize = value => `---\n${JSON.stringify(value)}\n---\n# Question\n\n## Scope\nProposed test.\n`;
  const check = change => validateHypothesis(serialize({ ...record, ...change }), filename, root);
  try {
    for (const status of ['reviewed', 'tested']) {
      assert.throws(() => check({ ...completed, status }), /editorialReview/);
      assert.throws(() => check({ ...completed, status, editorialReview: '../../missing.md' }), /editorialReview/);
      assert.throws(() => check({ ...completed, status, editorialReview: '../hypotheses' }), /editorialReview/);
      assert.throws(() => check({ ...completed, status, editorialReview: '../../../outside.md' }), /editorialReview/);
      assert.equal(check({ ...completed, status, editorialReview: '../../review.md' }).status, status);
    }
    assert.equal(check({ status: 'reviewed', editorialReview: '../../review.md' }).status, 'reviewed');
    assert.throws(() => check({ status: 'tested', editorialReview: '../../review.md' }), /completed analysis/);
    assert.throws(() => check({ status: 'tested', analysisStatus: 'infeasible', editorialReview: '../../review.md' }), /completed analysis/);
    // A review can be recorded while the record stays draft; a broken link is still an error.
    assert.equal(check({ editorialReview: '../../review.md' }).status, 'draft');
    assert.throws(() => check({ editorialReview: '../../missing.md' }), /editorialReview/);
    for (const status of ['superseded', 'rejected']) assert.equal(check({ status }).status, status);

    writeFileSync(filename, serialize(record));
    const mapFile = join(literature, 'map.md');
    writeFileSync(mapFile, serialize(map));
    assert.equal(validateResearch(root), 1);
    writeFileSync(mapFile, serialize({ ...map, status: 'reviewed' }));
    assert.throws(() => validateResearch(root), /map\.md: .*editorialReview/);
    writeFileSync(mapFile, serialize({ ...map, status: 'reviewed', editorialReview: '../../review.md' }));
    assert.equal(validateResearch(root), 1);
    writeFileSync(mapFile, serialize({ ...map, status: 'proven' }));
    assert.throws(() => validateResearch(root), /unknown status/);
    writeFileSync(mapFile, '# no frontmatter');
    assert.throws(() => validateResearch(root), /missing frontmatter/);
  } finally { rmSync(root, { recursive: true, force: true }); }
});

test('literature maps and nested records meet the same record rules as top-level hypotheses', () => {
  const root = mkdtempSync(join(tmpdir(), 'oh-maps-'));
  const folder = join(root, 'research/hypotheses');
  const literature = join(root, 'research/literature');
  for (const directory of [join(folder, 'nested'), join(literature, 'nested')]) mkdirSync(directory, { recursive: true });
  writeFileSync(join(root, 'plan.md'), '# Analysis');
  const record = { id: 'OH-0001', title: 'Question', description: 'A draft', date: '2026-12-12', updated: '2026-12-12', status: 'draft', confidence: 'low', kind: 'replication-refinement', analysis: '../../plan.md', tags: ['aging'], assumptions: ['A'], falsification: ['B'], sources: ['https://doi.org/10.1000/example'] };
  const map = { id: 'LM-0001', title: 'Map', description: 'A map', date: '2026-12-12', updated: '2026-12-12', status: 'draft', tags: ['aging'], sources: ['https://doi.org/10.1000/example'] };
  const serialize = value => `---\n${JSON.stringify(value)}\n---\n# Question\n\n## Scope\nProposed test.\n`;
  const place = (path, value) => writeFileSync(path, serialize(value));
  const mapFile = join(literature, 'map.md');
  try {
    place(join(folder, 'example.md'), record);
    place(mapFile, map);
    assert.equal(validateResearch(root), 1);

    for (const [change, message] of [
      [{ id: 'OH-0001' }, /id must be LM-/],
      [{ title: ' ' }, /title is required/],
      [{ description: undefined }, /description is required/],
      [{ date: '2026-02-30' }, /ISO dates/],
      [{ updated: '2025-01-01' }, /ISO dates/],
      [{ tags: [] }, /tags must/],
      [{ sources: undefined }, /sources must/],
      [{ sources: ['not a url'] }, /invalid source URL/],
      [{ sources: ['javascript:alert(1)'] }, /public HTTPS/],
      [{ sources: ['http://example.com'] }, /public HTTPS/],
      [{ sources: ['https://user:secret@example.com'] }, /public HTTPS/],
      [{ confidence: 'low' }, /unknown field: confidence/],
    ]) {
      place(mapFile, { ...map, ...change });
      assert.throws(() => validateResearch(root), message, JSON.stringify(change));
    }
    place(mapFile, map);

    const secondMap = join(literature, 'nested/second.md');
    place(secondMap, map);
    assert.throws(() => validateResearch(root), /Duplicate literature id: LM-0001/);
    place(secondMap, { ...map, id: 'LM-0002', status: 'reviewed', editorialReview: '../missing.md' });
    assert.throws(() => validateResearch(root), /nested\/second\.md: editorialReview/);
    place(secondMap, { ...map, id: 'LM-0002' });

    // The site publishes records from subfolders, so validation must reach them.
    const nested = join(folder, 'nested/second.md');
    place(nested, { ...record, id: 'OH-0002', analysis: '../../../plan.md', status: 'reviewed', editorialReview: '../missing.md' });
    assert.throws(() => validateResearch(root), /nested\/second\.md: editorialReview/);
    place(nested, { ...record, id: 'OH-0002', analysis: '../../../plan.md', analysisOutcom: 'inconclusive' });
    assert.throws(() => validateResearch(root), /unknown field: analysisOutcom/);
    place(nested, { ...record, id: 'OH-0002', analysis: '../../../plan.md' });
    assert.equal(validateResearch(root), 2);
  } finally { rmSync(root, { recursive: true, force: true }); }
});
