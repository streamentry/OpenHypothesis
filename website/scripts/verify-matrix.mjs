import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { readSiteConfig } from '../lib/site.mjs';
import { verifyBuild } from './verify-build.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const astroDirectory = path.join(root, 'node_modules/astro');
const astroPackage = JSON.parse(readFileSync(path.join(astroDirectory, 'package.json'), 'utf8'));
const astro = path.join(astroDirectory, typeof astroPackage.bin === 'string' ? astroPackage.bin : astroPackage.bin.astro);
const scenarios = [
  { name: 'preview', SITE_URL: '', BASE_PATH: '/' },
  { name: 'subpath', SITE_URL: 'https://openhypothesis.test', BASE_PATH: '/research/' },
];
for (const scenario of scenarios) {
  const output = `verification-builds/${scenario.name}`;
  const env = { ...process.env, SITE_URL: scenario.SITE_URL, BASE_PATH: scenario.BASE_PATH, ASTRO_TELEMETRY_DISABLED: '1' };
  execFileSync(process.execPath, [astro, 'build', '--force', '--outDir', output], { cwd: root, env, stdio: 'inherit' });
  verifyBuild(path.join(root, output), readSiteConfig(env));
}
