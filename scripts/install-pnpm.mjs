// Bootstrap the pinned package manager without running npm's vulnerable tar code.
import { createHash } from 'node:crypto';
import { mkdtemp, mkdir, readFile, writeFile, rm, rename, copyFile, chmod } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';

const destination = process.argv[2];
if (!destination) throw new Error('Usage: node install-pnpm.mjs <new-install-directory>');
const manifest = JSON.parse(await readFile(new URL('../tooling/pnpm-bootstrap.json', import.meta.url)));
const libc = process.report.getReport().header.glibcVersionRuntime ? '' : '-musl';
const target = `${process.platform}-${process.arch}${libc}`;
if (!manifest.packages[target]) throw new Error(`Unsupported bootstrap platform: ${target}`);
await mkdir(resolve(destination, '..'), { recursive: true });
const temporary = await mkdtemp(join(resolve(destination, '..'), '.gridfinity-pnpm-'));

async function extract(name, directory) {
  const { url, integrity } = manifest.packages[name];
  const response = await fetch(url, { signal: AbortSignal.timeout(60000) });
  if (!response.ok) throw new Error(`Download failed for ${name}: ${response.status}`);
  const archive = Buffer.from(await response.arrayBuffer());
  const actual = `sha512-${createHash('sha512').update(archive).digest('base64')}`;
  if (actual !== integrity) throw new Error(`Integrity mismatch for ${name}`);
  const file = join(temporary, `${name}.tgz`);
  await writeFile(file, archive);
  await mkdir(directory, { recursive: true });
  execFileSync('tar', ['-xzf', file, '--strip-components=1', '-C', directory]);
}

try {
  const installation = join(temporary, 'installation');
  const native = join(temporary, 'native');
  await extract('pnpm', installation);
  await extract(target, native);
  await copyFile(join(native, 'pnpm'), join(installation, 'pnpm'));
  await chmod(join(installation, 'pnpm'), 0o755);
  // pnpm's node-gyp bundle already uses tar 8. Apply its compatible patch release.
  const tar = join(installation, 'dist/node_modules/tar');
  await rm(tar, { recursive: true, force: true });
  await extract('tar', tar);
  const version = execFileSync(join(installation, 'pnpm'), ['--version'], { encoding: 'utf8' }).trim();
  if (version !== manifest.version) throw new Error(`Unexpected pnpm version: ${version}`);
  await mkdir(resolve(destination, '..'), { recursive: true });
  await rename(installation, resolve(destination));
  console.log(`Installed pnpm ${version} (${target}); registry archives verified with SHA-512`);
} finally {
  await rm(temporary, { recursive: true, force: true });
}
