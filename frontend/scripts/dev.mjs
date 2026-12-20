// Dev server: builds once, serves dist/, rebuilds on src changes.
import { spawn } from 'node:child_process'
import { watch } from 'node:fs'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { existsSync, statSync } from 'node:fs'
import { join, extname, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const dist = join(root, 'dist')
const PORT = 5173

const MIME = {
  '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon', '.woff2': 'font/woff2',
}

async function build() {
  await new Promise((resolve, reject) => {
    const p = spawn('node', [join(root, 'scripts/build.mjs')],
      { cwd: root, stdio: 'inherit' })
    p.on('exit', c => c === 0 ? resolve() : reject(new Error('build failed')))
  })
}

const server = createServer(async (req, res) => {
  try {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname)
    if (p === '/') p = '/index.html'
    let file = join(dist, p)
    if (!existsSync(file) || statSync(file).isDirectory()) file = join(dist, 'index.html')
    const body = await readFile(file)
    res.writeHead(200, { 'Content-Type': MIME[extname(file)] || 'application/octet-stream' })
    res.end(body)
  } catch {
    res.writeHead(404); res.end('not found')
  }
})

await build()
server.listen(PORT, () => console.log(`Dev server → http://localhost:${PORT}`))

let timer = null
watch(join(root, 'src'), { recursive: true }, () => {
  clearTimeout(timer)
  timer = setTimeout(() => { console.log('change detected, rebuilding…'); build().catch(e => console.error(e.message)) }, 400)
})
