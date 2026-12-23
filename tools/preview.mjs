// Takes a room's still picture, docs/NAME/preview.png, with Chrome: npm run preview -- NAME
// Build first. Set CHROME to the browser's path if it is not in the usual place on a Mac.
import { execFile } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { root, rooms } from './rooms.mjs';

if (!process.argv[2]) throw new Error('Name the room: npm run preview -- NAME');
const [{ name }] = await rooms(process.argv[2]);
const chrome = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png' };
const docs = new URL('docs/', root);
const server = createServer(async (req, res) => {
  const path = new URL(req.url, 'http://localhost').pathname.replace(/\/$/, '/index.html');
  try {
    const body = await readFile(new URL(`.${path}`, docs));
    res.setHeader('Content-Type', types[extname(path)] ?? 'application/octet-stream');
    res.end(body);
  } catch { res.writeHead(404).end(); }
}).listen(0, '127.0.0.1');
await new Promise((ok) => server.once('listening', ok));
const profile = await mkdtemp(join(tmpdir(), 'preview-'));
try {
  await promisify(execFile)(chrome, ['--headless=new', `--user-data-dir=${profile}`, '--hide-scrollbars',
    '--force-device-scale-factor=2', '--window-size=1100,860', '--virtual-time-budget=6000',
    `--screenshot=${fileURLToPath(new URL(`${name}/preview.png`, docs))}`, `http://127.0.0.1:${server.address().port}/${name}/`]);
} finally {
  server.close();
  await rm(profile, { recursive: true, force: true, maxRetries: 5 });
}
