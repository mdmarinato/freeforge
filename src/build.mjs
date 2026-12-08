import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { renderSite } from './render.mjs';

const config = new URL('../site.json', import.meta.url);
const output = new URL('../dist/', import.meta.url);

try {
  const html = renderSite(JSON.parse(await readFile(config, 'utf8')));
  await mkdir(output, { recursive: true });
  await copyFile(new URL('./style.css', import.meta.url), new URL('style.css', output));
  await writeFile(new URL('index.html', output), html);
  console.log('Built dist/index.html and dist/style.css');
} catch (error) {
  console.error(`FreeForge: ${error.message}`);
  process.exitCode = 1;
}
