// node src/render.mjs <raiz> <saida.mp4> <quadroIni> <quadroFim>
import { createRequire } from 'module'; const require = createRequire('/opt/'); let pw; try { pw = require('playwright'); } catch { pw = createRequire(import.meta.url)('/usr/local/lib/node_modules/playwright'); }
import http from 'http'; import fs from 'fs'; import path from 'path'; import { spawn } from 'child_process';
const [root, out, a, z] = process.argv.slice(2), FPS = 30;
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html')); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } const x = path.extname(f); r.writeHead(200, { 'content-type': { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' }[x] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.stack.slice(0, 600)));
await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction(() => window.ready); await p.evaluate(() => window.ready); await p.evaluate(t => renderAt(t), Math.max(0, +a - 1) / FPS);
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-vf', 'noise=alls=3:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-g', '60', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let i = +a; i < +z; i++) { const u = await p.evaluate(t => { renderAt(t); return document.getElementById('cv').toDataURL('image/jpeg', .96); }, i / FPS); if (!ff.stdin.write(Buffer.from(u.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 == 0) console.log(i); }
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); srv.close(); console.log('FIM', out);
