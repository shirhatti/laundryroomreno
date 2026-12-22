// Bundles the viewer. Each file's address carries a hash of its content, because
// browsers keep viewer.js for hours and would otherwise pair an old one with a new model.
import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { build } from 'esbuild';

const root = new URL('../', import.meta.url);
const hash = async (path) => createHash('sha256').update(await readFile(new URL(path, root))).digest('hex').slice(0, 10);

const model = await hash('docs/model.glb');
await build({
  absWorkingDir: new URL('.', root).pathname,
  entryPoints: ['viewer/viewer.js'],
  outfile: 'docs/viewer.js',
  bundle: true, minify: true, format: 'esm', legalComments: 'eof',
  define: { MODEL_URL: JSON.stringify(`model.glb?v=${model}`), PREVIEW_URL: JSON.stringify(`preview.png?v=${model}`) },
});
const page = await readFile(new URL('viewer/index.html', root), 'utf8');
if (!page.includes('src="viewer.js"')) throw new Error('index.html does not load viewer.js');
await writeFile(new URL('docs/index.html', root), page.replace('src="viewer.js"', `src="viewer.js?v=${await hash('docs/viewer.js')}"`));
