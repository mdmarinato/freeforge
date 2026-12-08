import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { renderSite } from './render.mjs';

const config = new URL('../site.json', import.meta.url);
const output = new URL('../dist/', import.meta.url);

try {
  const html = renderSite(JSON.parse(await readFile(config, 'utf8')));
  await mkdir(output, { recursive: true });
  await copyFile(new URL('./style.css', import.meta.url), new URL('style.css', output));
  await writeFile(new URL('index.html', output), html);
  if (process.argv.includes('--pages')) {
    const docs = new URL('../docs/', import.meta.url);
    await mkdir(docs, { recursive: true });
    await copyFile(new URL('style.css', output), new URL('style.css', docs));
    await copyFile(new URL('index.html', output), new URL('index.html', docs));
  }
  console.log('Built dist/index.html and dist/style.css');
} catch (error) {
  console.error(`freeforge: ${error.message}`);
  process.exitCode = 1;
}
