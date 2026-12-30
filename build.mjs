// Puts the page, its styles and its code into one index.html, so a visitor can never
// get a new script with an old page out of a cache. Run: npm install --no-save esbuild && node build.mjs
import { buildSync } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
const code = file => buildSync({ entryPoints: [file], bundle: true, format: 'esm', target: 'safari15', write: false, charset: 'utf8' }).outputFiles[0].text.replace(/<\/script/gi, '<\\/script'), js = code('js/main.js');
const put = (h, a, b) => { if (!h.includes(a)) throw new Error('Missing ' + a); return h.replace(a, () => b); };
let h = readFileSync('page.html', 'utf8');
h = put(h, '<link rel="stylesheet" href="style.css">', `<style>\n${readFileSync('style.css', 'utf8')}</style>`);
h = put(h, '<script src="config.js"></script><script type="module" src="js/main.js"></script>', `<script>\n${readFileSync('config.js', 'utf8')}</script>\n<script type="module">\n${js}</script>`);
writeFileSync('index.html', h.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<!-- Made by build.mjs from page.html, style.css and js/. Edit those, then rebuild. -->'));

// The figure editor is a second page with the same drawing code.
let e = readFileSync('editor-page.html', 'utf8');
e = put(e, '<script type="module" src="js/editor.js"></script>', `<script type="module">\n${code('js/editor.js')}</script>`);
writeFileSync('editor.html', e.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<!-- Made by build.mjs from editor-page.html and js/. Edit those, then rebuild. -->'));
