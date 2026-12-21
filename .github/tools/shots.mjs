// Gradiart näidised: laadib pildid, teeb ekraanipildid (praegune leht ja uus näidis).
import { chromium } from 'playwright';
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

const MAX_VIDEO = 40 * 1024 * 1024;

const root = path.resolve(process.argv[2] || 'sait');
const dirs = fs.readdirSync(root, { withFileTypes: true })
  .filter(d => d.isDirectory() && fs.existsSync(path.join(root, d.name, 'info.json')))
  .map(d => path.join(root, d.name));
const UA_PHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1';
const browser = await chromium.launch();

async function shot(url, file, phone) {
  const ctx = await browser.newContext(phone
    ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA_PHONE, locale: 'et-EE' }
    : { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, locale: 'et-EE' });
  const page = await ctx.newPage();
  try {
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(2500);
    const buf = await page.screenshot({ type: 'png' });
    await sharp(buf).jpeg({ quality: 78, mozjpeg: true }).toFile(file);
    console.log('ok', path.relative(root, file));
    return true;
  } catch (e) {
    console.log('viga', url, e.message.split('\n')[0]);
    return false;
  } finally {
    await ctx.close();
  }
}

for (const dir of dirs) {
  const info = JSON.parse(fs.readFileSync(path.join(dir, 'info.json'), 'utf8'));
  for (const p of info.pildid || []) {
    const f = path.join(dir, p.fail);
    if (fs.existsSync(f) || !p.url) continue;
    try {
      const r = await fetch(p.url);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      fs.mkdirSync(path.dirname(f), { recursive: true });
      await sharp(Buffer.from(await r.arrayBuffer())).resize({ width: 1600, withoutEnlargement: true }).jpeg({ quality: 80, mozjpeg: true }).toFile(f);
      console.log('pilt', path.relative(root, f));
    } catch (e) { console.log('pildi viga', p.url, e.message); }
  }
  // Video esimesel ekraanil (ainult kui omanik selle tellis): laadib, pakib väikeseks (H.264, ilma helita).
  const v = info.video;
  if (v && v.url && /^uus\/[a-z0-9-]+\.mp4$/.test(v.fail || '') && !fs.existsSync(path.join(dir, v.fail))) {
    const f = path.join(dir, v.fail), tmp = f + '.allalaetud';
    try {
      const r = await fetch(v.url);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      if (buf.length > MAX_VIDEO) throw new Error('liiga suur: ' + buf.length);
      fs.writeFileSync(tmp, buf);
      const ff = spawnSync('ffmpeg', ['-y', '-v', 'error', '-i', tmp, '-an', '-t', '12', '-vf', 'scale=1280:-2', '-c:v', 'libx264',
        '-preset', 'veryfast', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f], { stdio: 'inherit' });
      if (ff.status !== 0 || !fs.existsSync(f)) { fs.rmSync(f, { force: true }); fs.renameSync(tmp, f); }
      console.log('video', path.relative(root, f), fs.statSync(f).size);
    } catch (e) { console.log('video viga', v.url, e.message); }
    finally { fs.rmSync(tmp, { force: true }); }
  }
  if (info.url && !fs.existsSync(path.join(dir, 'enne-arvuti.jpg'))) {
    await shot(info.url, path.join(dir, 'enne-arvuti.jpg'), false);
    await shot(info.url, path.join(dir, 'enne-telefon.jpg'), true);
  }
  const uus = path.join(dir, 'uus', 'index.html');
  if (fs.existsSync(uus)) {
    const h = crypto.createHash('sha1');
    h.update(fs.readFileSync(uus));
    for (const f of fs.readdirSync(path.dirname(uus)).sort()) if (/\.(jpe?g|png|webp|mp4)$/i.test(f)) h.update(f + fs.statSync(path.join(path.dirname(uus), f)).size);
    const hash = h.digest('hex'), hf = path.join(dir, 'uus.hash');
    if (!fs.existsSync(hf) || fs.readFileSync(hf, 'utf8').trim() !== hash || !fs.existsSync(path.join(dir, 'uus-arvuti.jpg'))) {
      const u = pathToFileURL(uus).href;
      const a = await shot(u, path.join(dir, 'uus-arvuti.jpg'), false);
      const b = await shot(u, path.join(dir, 'uus-telefon.jpg'), true);
      if (a && b) fs.writeFileSync(hf, hash + '\n');
    }
  }
}
await browser.close();
