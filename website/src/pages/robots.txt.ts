import type { APIRoute } from 'astro';
import { absoluteUrl, siteConfig } from '../../lib/site.mjs';

export const GET: APIRoute = () => new Response(siteConfig.preview
  ? 'User-agent: *\nDisallow: /\n'
  : `User-agent: *\nAllow: ${siteConfig.base}\nSitemap: ${absoluteUrl('sitemap.xml')}\n`,
{ headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
