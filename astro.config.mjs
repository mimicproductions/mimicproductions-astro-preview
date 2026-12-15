import { defineConfig } from 'astro/config';
export default defineConfig({site:'https://www.mimicproductions.com',base:process.env.PREVIEW_BASE||'/',output:'static',outDir:process.env.SITE_ENV==='production'?'./dist-production':'./dist',trailingSlash:'always'});
