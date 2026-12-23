// Starts a room from shared/new-room: npm run new-room -- NAME "Title"
import { cp, mkdir, readFile, readdir, rename, writeFile } from 'node:fs/promises';
import { root } from './rooms.mjs';

const [name, title] = process.argv.slice(2);
if (!/^[a-z][a-z0-9-]*$/.test(name ?? '') || !title || /["\\<>&]/.test(title)) {
  throw new Error('Use: npm run new-room -- NAME "Title", with NAME in lowercase letters, digits and dashes');
}
const room = new URL(`rooms/${name}/`, root);
await mkdir(room); // stops here if the room exists
await cp(new URL('shared/new-room/', root), room, { recursive: true });
await rename(new URL('drawings/room.py', room), new URL(`drawings/${name}.py`, room));
for (const entry of await readdir(room, { recursive: true, withFileTypes: true })) {
  if (!entry.isFile()) continue;
  const path = `${entry.parentPath}/${entry.name}`;
  const text = await readFile(path, 'utf8');
  await writeFile(path, text.replaceAll('ROOM_NAME', name).replaceAll('ROOM_TITLE', title));
}
console.log(`Made rooms/${name}. Its sizes are placeholders: set them before drawing anything.`);
