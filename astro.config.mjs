import { defineConfig } from 'astro/config';
export default defineConfig({site:'https://www.mimicproductions.com',base:process.env.PREVIEW_BASE||'/',output:'static',trailingSlash:'always'});
