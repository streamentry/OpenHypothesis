import type { APIRoute } from 'astro';
import { analysisFigures, readAnalysisFigure } from '../../../lib/analysis-reports.mjs';

export function getStaticPaths() {
  return analysisFigures.map(figure => ({
    params: { path: figure.route.replace(/^figures\//, '').replace(/\.png$/, '') },
    props: { route: figure.route },
  }));
}

export const GET: APIRoute = ({ props }) => new Response(new Uint8Array(readAnalysisFigure(props.route)), {
  headers: { 'Content-Type': 'image/png' },
});
