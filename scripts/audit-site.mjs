// Run from the repository root: node scripts/audit-site.mjs
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
const root = process.cwd();
const walk = d => readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(join(d,e.name)) : [join(d,e.name)]);
const pages = ['de','en','es','fr','it','pt','ja','zh','nl','ar','ko','hi'].flatMap(walk).filter(p => p.endsWith('.html'));
const errors = [];
const versions = { css: new Set(), js: new Set() };
const report = (page, message) => errors.push(page + ': ' + message);
const destination = (page, url) => {
  const clean = url.split(/[?#]/)[0];
  if (!clean || /^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(clean)) return true;
  const path = clean.startsWith('/') ? resolve(root, '.' + clean) : resolve(root, dirname(page), clean);
  return [path, path + '.html', join(path,'index.html')].some(existsSync);
};
for (const page of pages) {
  const html = readFileSync(page,'utf8');
  if (/fonts\.(?:googleapis|gstatic)\.com/i.test(html)) report(page, 'external Google Fonts reference');
  for (const [kind, pattern] of [['css',/href=["'](\/styles\.css[^"']*)["']/],['js',/src=["'](\/script\.js[^"']*)["']/]]) {
    const found = html.match(pattern);
    if (!found) report(page, 'missing shared ' + kind); else versions[kind].add(found[1]);
  }
  const ids = [...html.matchAll(/\bid=["']([^"']+)["']/g)].map(m=>m[1]);
  for (const id of new Set(ids.filter((v,i)=>ids.indexOf(v)!==i))) report(page,'duplicate id '+id);
  for (const [,url] of html.matchAll(/\b(?:href|src|poster)=["']([^"']+)["']/g)) {
    if (!destination(page,url)) report(page,'missing target '+url);
    if (url.startsWith('#') && url.length>1 && !ids.includes(url.slice(1))) report(page,'missing anchor '+url);
  }
  for (const [,srcset] of html.matchAll(/\bsrcset=["']([^"']+)["']/g)) {
    for (const entry of srcset.split(',')) {
      const url = entry.trim().split(/\s+/)[0];
      if (!destination(page,url)) report(page,'missing responsive source '+url);
    }
  }
  for (const [tag] of html.matchAll(/<img\b[^>]*>/gi)) if (!/\balt\s*=/.test(tag)) report(page,'missing img alt');
}
for (const [kind, values] of Object.entries(versions)) if (values.size!==1) errors.push('Inconsistent '+kind+' versions: '+[...values].join(', '));
const css = readFileSync('styles.css','utf8');
if (/fonts\.(?:googleapis|gstatic)\.com/i.test(css)) errors.push('External Google Fonts reference in CSS');
const fontPaths = [...css.matchAll(/url\(\s*['"]?(\/assets\/fonts\/[^)'"]+\.woff2)['"]?\s*\)/g)].map(m=>m[1]);
if (!fontPaths.length) errors.push('Missing local WOFF2 declarations');
for (const path of new Set(fontPaths)) {
  const local = resolve(root, '.' + path);
  if (!existsSync(local)) errors.push('Missing font ' + path);
  else if (readFileSync(local).subarray(0,4).toString() !== 'wOF2') errors.push('Invalid WOFF2 header ' + path);
}
console.log('Checked '+pages.length+' production HTML pages.');
for (const error of errors) console.error(error);
console.log(errors.length ? errors.length+' findings.' : 'No findings in static checks.');
process.exitCode = errors.length ? 1 : 0;
