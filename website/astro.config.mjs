import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import { siteConfig } from './lib/site.mjs';
import { remarkResearchLinks, rehypeAccessibleTables } from './lib/markdown.mjs';

export default defineConfig({
  site: siteConfig.site,
  base: siteConfig.base,
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory' },
  markdown: {
    processor: unified({
      remarkPlugins: [remarkResearchLinks],
      rehypePlugins: [rehypeAccessibleTables],
    }),
  },
});
