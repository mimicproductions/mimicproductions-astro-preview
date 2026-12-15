import policies from '../data/seo-policies.json';
export const isProduction=process.env.SITE_ENV==='production';
export function renderHead(head:string,slug:string){
 if(!isProduction)return head;
 const policy=(policies as Record<string,{robots:string[]}>)[slug];
 const cleaned=head.replace(/<meta\b[^>]*\bname=["'](?:robots|googlebot|bingbot)["'][^>]*>/gi,'');
 return cleaned+(policy?.robots||[]).join('');
}
