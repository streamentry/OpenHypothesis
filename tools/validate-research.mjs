import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { resolve, dirname, relative, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

const statuses = new Set(['draft', 'reviewed', 'tested', 'superseded', 'rejected']);
const confidenceLevels = new Set(['low', 'moderate', 'high']);
const analysisStatuses = new Set(['not-started', 'planned', 'in-progress', 'infeasible', 'completed']);
const outcomes = new Set(['conditional-support', 'contradiction', 'inconclusive']);
const text = value => typeof value === 'string' && value.trim().length > 0;
const date = value => typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value)
  && Number.isFinite(Date.parse(value)) && new Date(value).toISOString().slice(0, 10) === value;

const promoted = new Set(['reviewed', 'tested']);
// Keep these fields in step with the strict schemas in website/src/content.config.ts.
const commonFields = ['id', 'title', 'description', 'date', 'updated', 'status', 'tags', 'sources', 'editorialReview'];
const literatureFields = new Set(commonFields);
const hypothesisFields = new Set([...commonFields, 'confidence', 'kind', 'analysisStatus', 'analysisOutcome', 'analysisResult', 'assumptions', 'falsification', 'analysis']);

function readFrontmatter(source, fail) {
  const match = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
  if (!match) fail('missing frontmatter');
  let data;
  try { data = JSON.parse(match[1]); } catch { fail('use a JSON object inside YAML frontmatter delimiters'); }
  if (!data || Array.isArray(data) || typeof data !== 'object') fail('frontmatter must be an object');
  return { data, body: source.slice(match[0].length) };
}

const linkedFile = (value, filename, root) => {
  if (!text(value)) return false;
  const target = resolve(dirname(filename), value);
  return target.startsWith(resolve(root) + sep) && existsSync(target) && statSync(target).isFile();
};

// docs/review-rubric.md and README.md: no record leaves draft for reviewed or
// tested without a recorded human editorial review. This can only check that a
// record is linked, never that a person approved it.
function validateEditorialGate(data, filename, root, fail) {
  if (!statuses.has(data.status)) fail('unknown status');
  if (data.editorialReview !== undefined && !linkedFile(data.editorialReview, filename, root)) {
    fail('editorialReview must link to an existing file within the repository');
  }
  if (promoted.has(data.status) && data.editorialReview === undefined) {
    fail(`status ${data.status} requires editorialReview, a link to the recorded human editorial review; keep the record draft until one exists`);
  }
}

function requireText(data, keys, fail) {
  for (const key of keys) if (!text(data[key])) fail(`${key} is required`);
}

function requireTextList(data, keys, fail) {
  for (const key of keys) {
    if (!Array.isArray(data[key]) || !data[key].length || !data[key].every(text)) fail(`${key} must contain nonempty strings`);
  }
}

// Rules every published record shares, whatever its type.
function validateCommon(data, fields, filename, root, fail) {
  const unknown = Object.keys(data).find(key => !fields.has(key));
  if (unknown !== undefined) fail(`unknown field: ${unknown}`);
  requireText(data, ['title', 'description'], fail);
  validateEditorialGate(data, filename, root, fail);
  if (!date(data.date) || !date(data.updated) || data.updated < data.date) fail('invalid or reversed ISO dates');
  requireTextList(data, ['tags', 'sources'], fail);
  for (const sourceUrl of data.sources) {
    let url;
    try { url = new URL(sourceUrl); } catch { fail('invalid source URL'); }
    if (url.protocol !== 'https:' || url.username || url.password) fail('sources require public HTTPS URLs without credentials');
  }
}

export function validateLiterature(source, filename, root) {
  const fail = message => { throw new Error(`${relative(root, filename)}: ${message}`); };
  const { data } = readFrontmatter(source, fail);
  if (!/^LM-\d{4}$/.test(data.id)) fail('id must be LM- followed by four digits');
  validateCommon(data, literatureFields, filename, root, fail);
  return data;
}

export function validateHypothesis(source, filename, root) {
  const fail = message => { throw new Error(`${relative(root, filename)}: ${message}`); };
  const { data, body } = readFrontmatter(source, fail);
  if (!/^OH-\d{4}$/.test(data.id)) fail('id must be OH- followed by four digits');
  validateCommon(data, hypothesisFields, filename, root, fail);
  requireText(data, ['kind', 'analysis'], fail);
  if (!confidenceLevels.has(data.confidence)) fail('unknown confidence');
  requireTextList(data, ['assumptions', 'falsification'], fail);
  if (!linkedFile(data.analysis, filename, root)) fail('analysis must link to an existing file within the repository');
  if (!analysisStatuses.has(data.analysisStatus ?? 'not-started')) fail('unknown analysis status');
  if (data.analysisStatus === 'completed') {
    if (!outcomes.has(data.analysisOutcome) || !text(data.analysisResult)) fail('completed analysis requires a bounded outcome and result link');
    if (!linkedFile(data.analysisResult, filename, root)) fail('analysisResult must link to an existing file within the repository');
  } else if (data.analysisOutcome !== undefined || data.analysisResult !== undefined) fail('unfinished analysis cannot claim a result');
  if (data.status === 'tested' && data.analysisStatus !== 'completed') fail('status tested requires a completed analysis with a linked result');
  if (!/^## /m.test(body)) fail('research body requires structured sections');
  return data;
}

// The site loads records with a **/*.md glob, so subfolders count here too.
function validateFolder(directory, root, validate, kind) {
  const ids = new Set();
  const names = readdirSync(directory, { recursive: true }).filter(name => name.endsWith('.md')).sort();
  for (const name of names) {
    const filename = resolve(directory, name);
    const { id } = validate(readFileSync(filename, 'utf8'), filename, root);
    if (ids.has(id)) throw new Error(`Duplicate ${kind} id: ${id}`);
    ids.add(id);
  }
  return names.length;
}

export function validateResearch(root) {
  const count = validateFolder(resolve(root, 'research/hypotheses'), root, validateHypothesis, 'hypothesis');
  if (!count) throw new Error('No hypotheses found');
  const maps = resolve(root, 'research/literature');
  if (existsSync(maps)) validateFolder(maps, root, validateLiterature, 'literature');
  return count;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const count = validateResearch(process.cwd());
    console.log(`Validated ${count} hypothesis record(s). This checks structure and that promoted records link a review record, not scientific truth or that a person approved anything.`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
