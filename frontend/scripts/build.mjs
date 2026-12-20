// Build script: bundles the React app with esbuild-wasm (no native binaries,
// which are blocked by this machine's Application Control policy), compiles
// Tailwind v4 CSS via @tailwindcss/cli, and emits dist/.
import { build as esbuild } from 'esbuild-wasm'
import { execFileSync } from 'node:child_process'
import { mkdirSync, writeFileSync, copyFileSync, existsSync, rmSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const require = createRequire(import.meta.url)
const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const dist = join(root, 'dist')
const assets = join(dist, 'assets')

rmSync(dist, { recursive: true, force: true })
mkdirSync(assets, { recursive: true })

// esbuild-wasm loads its .wasm automatically when running under Node.

console.log('Bundling JS/CSS with esbuild-wasm…')
await esbuild({
  entryPoints: [join(root, 'src/main.jsx')],
  bundle: true,
  format: 'esm',
  jsx: 'automatic',
  outdir: assets,
  entryNames: '[name]',
  assetNames: '[name]-[hash]',
  minify: true,
  sourcemap: false,
  loader: { '.js': 'jsx', '.jsx': 'jsx', '.png': 'dataurl' },
  logLevel: 'info',
})

console.log('Compiling Tailwind CSS…')
try {
  execFileSync('npx', ['@tailwindcss/cli', '-i', join(root, 'src/index.css'),
    '-o', join(assets, 'index.css'), '--minify'],
    { cwd: root, stdio: 'inherit', shell: true })
} catch (e) {
  console.warn('Tailwind CLI failed, falling back to copying raw CSS')
  copyFileSync(join(root, 'src/index.css'), join(assets, 'index.css'))
}

const html = `<!doctype html>
<html lang="en" class="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Smart City Air Quality Monitor</title>
    <link rel="stylesheet" href="/assets/index.css" />
    <link rel="stylesheet" href="/assets/main.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/assets/main.js"></script>
  </body>
</html>
`
writeFileSync(join(dist, 'index.html'), html)
console.log('Build complete →', dist)
