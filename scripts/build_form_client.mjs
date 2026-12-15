import {build} from 'esbuild';
await build({entryPoints:['src/enquiry.ts'],outfile:'public/assets/enquiry.js',bundle:true,format:'esm',target:'es2020',minify:true});
