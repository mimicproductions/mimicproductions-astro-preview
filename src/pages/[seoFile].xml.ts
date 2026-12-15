import {readFileSync} from 'node:fs';
import sitemaps from '../data/seo-sitemaps.json';
export const prerender=true;
export function getStaticPaths(){return sitemaps.map(file=>({params:{seoFile:file.replace(/\.xml$/,'')},props:{file}}))}
export function GET({props}:{props:{file:string}}){return new Response(readFileSync(`src/data/seo-source/${props.file}`,'utf8'),{headers:{'Content-Type':'application/xml; charset=utf-8'}})}
