import { defineConfig } from 'astro/config';
import { fileURLToPath } from 'node:url';
import { unified } from '@astrojs/markdown-remark';
import { siteConfig } from './lib/site.mjs';
import { remarkResearchLinks, rehypeAccessibleTables, rehypeResearchFigures } from './lib/markdown.mjs';

export default defineConfig({
  site: siteConfig.site,
  base: siteConfig.base,
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory' },
  vite: {
    define: { __OPENHYPOTHESIS_REPOSITORY_ROOT__: JSON.stringify(fileURLToPath(new URL('../', import.meta.url))) },
  },
  markdown: {
    processor: unified({
      remarkPlugins: [remarkResearchLinks],
      rehypePlugins: [rehypeAccessibleTables, rehypeResearchFigures],
    }),
  },
});
