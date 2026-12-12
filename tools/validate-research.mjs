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

export function validateHypothesis(source, filename, root) {
  const fail = message => { throw new Error(`${relative(root, filename)}: ${message}`); };
  const match = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/);
  if (!match) fail('missing frontmatter');
  let data;
  try { data = JSON.parse(match[1]); } catch { fail('use a JSON object inside YAML frontmatter delimiters'); }
  if (!data || Array.isArray(data) || typeof data !== 'object') fail('frontmatter must be an object');
  if (!/^OH-\d{4}$/.test(data.id)) fail('id must be OH- followed by four digits');
  for (const key of ['title', 'description', 'kind', 'analysis']) if (!text(data[key])) fail(`${key} is required`);
  if (!statuses.has(data.status)) fail('unknown status');
  if (!confidenceLevels.has(data.confidence)) fail('unknown confidence');
  if (!date(data.date) || !date(data.updated) || data.updated < data.date) fail('invalid or reversed ISO dates');
  for (const key of ['tags', 'assumptions', 'falsification', 'sources']) {
    if (!Array.isArray(data[key]) || !data[key].length || !data[key].every(text)) fail(`${key} must contain nonempty strings`);
  }
  for (const sourceUrl of data.sources) {
    let url;
    try { url = new URL(sourceUrl); } catch { fail('invalid source URL'); }
    if (url.protocol !== 'https:' || url.username || url.password) fail('sources require public HTTPS URLs without credentials');
  }
  const analysis = resolve(dirname(filename), data.analysis);
  if (!analysis.startsWith(resolve(root) + sep) || !existsSync(analysis) || !statSync(analysis).isFile()) fail('analysis must link to an existing file within the repository');
  if (!analysisStatuses.has(data.analysisStatus ?? 'not-started')) fail('unknown analysis status');
  if (data.analysisStatus === 'completed') {
    if (!outcomes.has(data.analysisOutcome) || !text(data.analysisResult)) fail('completed analysis requires a bounded outcome and result link');
    const result = resolve(dirname(filename), data.analysisResult);
    if (!result.startsWith(resolve(root) + sep) || !existsSync(result) || !statSync(result).isFile()) fail('analysisResult must link to an existing file within the repository');
  } else if (data.analysisOutcome !== undefined || data.analysisResult !== undefined) fail('unfinished analysis cannot claim a result');
  const body = source.slice(match[0].length);
  if (!/^## /m.test(body)) fail('research body requires structured sections');
  return data;
}

export function validateResearch(root) {
  const directory = resolve(root, 'research/hypotheses');
  const ids = new Set();
  const files = readdirSync(directory).filter(name => name.endsWith('.md')).sort();
  if (!files.length) throw new Error('No hypotheses found');
  for (const name of files) {
    const filename = resolve(directory, name);
    const data = validateHypothesis(readFileSync(filename, 'utf8'), filename, root);
    if (ids.has(data.id)) throw new Error(`Duplicate hypothesis id: ${data.id}`);
    ids.add(data.id);
  }
  return files.length;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const count = validateResearch(process.cwd());
    console.log(`Validated ${count} hypothesis record(s). This checks structure, not scientific truth or editorial approval.`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
