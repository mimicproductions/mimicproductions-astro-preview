import {readFileSync} from 'node:fs';
export const prerender=true;
export function GET(){const text=process.env.SITE_ENV==='production'?readFileSync('src/data/seo-source/robots.txt','utf8'):'User-agent: *\nDisallow: /\n';return new Response(text,{headers:{'Content-Type':'text/plain; charset=utf-8'}})}
