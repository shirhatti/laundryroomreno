// Finds the rooms: each folder in rooms/ that has a room.json.
import { readdir, readFile } from 'node:fs/promises';

export const root = new URL('../', import.meta.url);

export async function rooms(only) {
  const names = only ? [only] : (await readdir(new URL('rooms/', root), { withFileTypes: true }))
    .filter((d) => d.isDirectory()).map((d) => d.name).sort();
  return Promise.all(names.map(async (name) => {
    const room = JSON.parse(await readFile(new URL(`rooms/${name}/room.json`, root), 'utf8'));
    for (const key of ['title', 'summary', 'options']) if (!room[key]?.length) throw new Error(`rooms/${name}/room.json needs "${key}"`);
    return { name, ...room };
  }));
}
