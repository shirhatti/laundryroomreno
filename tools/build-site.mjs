// Builds the pages in docs/: the room list, and each room's page and viewer.
// Each file's address carries a hash of its content, because browsers keep viewer.js
// for hours and would otherwise pair an old one with a new model.
import { createHash } from 'node:crypto';
import { access, readFile, writeFile } from 'node:fs/promises';
import { build } from 'esbuild';
import { root, rooms } from './rooms.mjs';

const read = (path) => readFile(new URL(path, root), 'utf8');
const hash = async (path) => createHash('sha256').update(await readFile(new URL(path, root))).digest('hex').slice(0, 10);
const plain = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const fill = (html, values) => html.replace(/\{\{(\w+)\}\}/g, (_, key) => {
  if (!(key in values)) throw new Error(`No value for {{${key}}}`);
  return values[key];
});
const indent = (html) => html.replace(/^(?=.)/gm, '  ');

await writeFile(new URL('docs/site.css', root), await read('shared/viewer/site.css'));
const css = `site.css?v=${await hash('docs/site.css')}`;
const views = (await read('shared/viewer/views.html')).trimEnd();

const cards = [];
for (const { name, title, summary } of await rooms()) {
  const model = await hash(`docs/${name}/model.glb`);
  await build({
    absWorkingDir: new URL('.', root).pathname,
    entryPoints: [`rooms/${name}/viewer.js`],
    outfile: `docs/${name}/viewer.js`,
    bundle: true, minify: true, format: 'esm', legalComments: 'eof',
    define: { MODEL_URL: JSON.stringify(`model.glb?v=${model}`), PREVIEW_URL: JSON.stringify(`preview.png?v=${model}`) },
  });
  const words = { title: plain(title), summary: plain(summary) };
  await writeFile(new URL(`docs/${name}/index.html`, root), fill(await read('shared/viewer/room.html'), {
    ...words,
    css: `../${css}`,
    js: `viewer.js?v=${await hash(`docs/${name}/viewer.js`)}`,
    page: indent(fill(await read(`rooms/${name}/page.html`), { views })),
  }));
  const picture = await access(new URL(`docs/${name}/preview.png`, root)).then(() => true, () => false);
  if (!picture) console.log(`${title} has no picture yet: npm run preview -- ${name}, then build again.`);
  cards.push(`  <li><a href="${name}/">${picture ? `<img src="${name}/preview.png?v=${model}" alt="">` : ''}<h2>${words.title}</h2><p>${words.summary}</p></a></li>`);
}
await writeFile(new URL('docs/index.html', root), fill(await read('shared/viewer/home.html'), { css, rooms: cards.join('\n') }));
