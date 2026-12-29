const fs = require('fs');
const path = require('path');
const { spawn, execFileSync } = require('child_process');
const { once } = require('events');
const [root, mode] = process.argv.slice(2);
const mod = path.join(root, 'node_modules');
const pw = path.join(mod, 'playwright-core');
const { chromium } = require(pw);

async function launch() {
  for (const channel of ['chrome', 'msedge', undefined]) {
    try {
      return await chromium.launch({
        channel,
        headless: true,
        chromiumSandbox: process.platform === 'linux' && process.getuid() !== 0,
      });
    } catch {}
  }
  if (mode !== 'setup') throw Error('Thiếu trình duyệt. Chạy setup để bổ sung Chromium.');
  execFileSync(process.execPath, [path.join(pw, 'cli.js'), 'install', 'chromium', '--only-shell'], { stdio: 'inherit' });
  return chromium.launch();
}

function auditTimestamps(scenes, seconds) {
  const maxT = Math.max(0, seconds - 0.01);
  const out = [];
  const seen = new Set();
  for (let i = 0; i < scenes.length; i++) {
    const s0 = scenes[i].start;
    const s1 = i + 1 < scenes.length ? scenes[i + 1].start : seconds;
    const dur = Math.max(0, s1 - s0);
    const pad = Math.min(0.25, dur * 0.15);
    const pts = [
      { t: s0 + pad, label: `scene-${i + 1}-start` },
      { t: (s0 + s1) / 2, label: `scene-${i + 1}-mid` },
      { t: s1 - pad, label: `scene-${i + 1}-end` },
    ];
    for (const pt of pts) {
      const clamped = Math.round(Math.min(maxT, Math.max(0, pt.t)) * 1000) / 1000;
      const key = clamped.toFixed(3);
      if (!seen.has(key)) {
        seen.add(key);
        out.push({ t: clamped, label: pt.label });
      }
    }
  }
  return out;
}

function installCanvasTextHook() {
  window.__tvCanvasTexts = [];
  const proto = CanvasRenderingContext2D.prototype;
  const origFill = proto.fillText;
  const origStroke = proto.strokeText;

  function record(ctx, method, text, x, y, maxWidth) {
    try {
      const canvas = ctx.canvas;
      if (!canvas || !canvas.isConnected) return;
      if (canvas.id !== 'film' && canvas.id !== 'explainer-canvas') return;
      const str = String(text ?? '').trim();
      if (!str) return;
      const alpha = typeof ctx.globalAlpha === 'number' ? ctx.globalAlpha : 1;
      if (alpha <= 0.05) return;

      const m = ctx.measureText(str);
      const fontMatch = /(\d+(?:\.\d+)?)px/.exec(ctx.font || '');
      const fontSize = fontMatch ? parseFloat(fontMatch[1]) : 16;
      const leftOff = typeof m.actualBoundingBoxLeft === 'number' ? m.actualBoundingBoxLeft : 0;
      const rightOff = typeof m.actualBoundingBoxRight === 'number' ? m.actualBoundingBoxRight : m.width;
      const ascent = typeof m.actualBoundingBoxAscent === 'number' ? m.actualBoundingBoxAscent : fontSize * 0.8;
      const descent = typeof m.actualBoundingBoxDescent === 'number' ? m.actualBoundingBoxDescent : fontSize * 0.2;

      const measuredW = Math.max(0, leftOff + rightOff);
      const drawW = typeof maxWidth === 'number' && Number.isFinite(maxWidth) && maxWidth > 0
        ? Math.min(measuredW, maxWidth)
        : measuredW;
      const scaleX = measuredW > 0 ? drawW / measuredW : 1;

      const x0 = x - leftOff * scaleX;
      const x1 = x + rightOff * scaleX;
      const y0 = y - ascent;
      const y1 = y + descent;

      const tf = typeof ctx.getTransform === 'function' ? ctx.getTransform() : { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 };
      const corners = [
        [x0, y0],
        [x1, y0],
        [x1, y1],
        [x0, y1],
      ].map(([px, py]) => [tf.a * px + tf.c * py + tf.e, tf.b * px + tf.d * py + tf.f]);

      const cRect = canvas.getBoundingClientRect();
      const sx = canvas.width > 0 ? cRect.width / canvas.width : 1;
      const sy = canvas.height > 0 ? cRect.height / canvas.height : 1;
      const xs = corners.map((p) => cRect.left + p[0] * sx);
      const ys = corners.map((p) => cRect.top + p[1] * sy);
      window.__tvCanvasTexts.push({
        id: 'canvas-' + window.__tvCanvasTexts.length,
        method,
        text: str,
        alpha,
        rect: {
          left: Math.min(...xs),
          top: Math.min(...ys),
          right: Math.max(...xs),
          bottom: Math.max(...ys),
        },
      });
    } catch {}
  }

  proto.fillText = function fillTextHook(text, x, y, maxWidth) {
    record(this, 'fillText', text, x, y, maxWidth);
    return origFill.apply(this, arguments);
  };
  proto.strokeText = function strokeTextHook(text, x, y, maxWidth) {
    record(this, 'strokeText', text, x, y, maxWidth);
    return origStroke.apply(this, arguments);
  };
}

function compose(t) {
  const job = window.TV.project;
  const pal = window.TV.palette || job.palette || {};
  const typo = window.TV.typography || job.typography || {};
  const canvas = document.querySelector('canvas#explainer-canvas,canvas#film');
  const c = (window.TV.output ||= document.createElement('canvas'));
  c.width = job.width;
  c.height = job.height;
  const g = c.getContext('2d');
  const w = c.width;
  const h = c.height;
  const u = Math.min(w, h) / 720;
  g.drawImage(canvas, 0, 0, w, h);
  let i = job.scenes.findLastIndex((s) => s.start <= t);
  let s = job.scenes[i];
  let end = job.scenes[i + 1]?.start ?? job.seconds;
  const alpha = Math.min(1, (t - s.start + 0.07) * 5, (end - t) * 6);
  g.globalAlpha = Math.max(0, alpha);
  g.textAlign = 'center';
  g.textBaseline = 'middle';

  const fontFamily = typo.fontFamily || '"Segoe UI",Arial,sans-serif';
  const titleWeight = Number.isInteger(typo.titleWeight) ? typo.titleWeight : 700;
  const captionWeight = Number.isInteger(typo.captionWeight) ? typo.captionWeight : 600;
  const maxLines = Math.max(1, Math.min(3, Number.isInteger(job.maxLines) ? job.maxLines : (Number.isInteger(typo.maxLines) ? Math.max(2, typo.maxLines) : 3)));

  function lines(text, sz, weight, limit) {
    g.font = `${weight} ${sz}px ${fontFamily}`;
    const result = [];
    for (const word of text.normalize('NFC').split(/\s+/)) {
      if (g.measureText(word).width > limit) throw Error('Từ quá dài: ' + word);
      const n = result.length - 1;
      if (n >= 0 && g.measureText(result[n] + ' ' + word).width <= limit) result[n] += ' ' + word;
      else result.push(word);
    }
    if (result.length > maxLines) throw Error('Rút ngắn chữ ở cảnh ' + (i + 1));
    return result;
  }

  let titleBottom = 0;
  if (s.title) {
    const sz = 42 * u;
    const txt = lines(s.title, sz, titleWeight, w * 0.86);
    titleBottom = h * 0.125 + (txt.length - 1) * sz * 1.18 + sz * 0.65;
    g.fillStyle = job.titleColor || pal.text || '#171e32';
    txt.forEach((line, k) => g.fillText(line, w / 2, h * 0.125 + k * sz * 1.18));
  }
  if (s.caption) {
    const sz = 27 * u;
    const txt = lines(s.caption, sz, captionWeight, Math.min(w * 0.82, 900 * u));
    const tw = Math.max(...txt.map((x) => g.measureText(x).width)) + 42 * u;
    const th = (txt.length * 36 + 26) * u;
    const y = h * 0.905 - th;
    if (tw > w || y < titleBottom + 8 * u) throw Error('Tiêu đề và phụ đề thiếu chỗ ở cảnh ' + (i + 1));
    g.fillStyle = job.captionBg || 'rgba(12,20,40,0.87)';
    g.beginPath();
    g.roundRect((w - tw) / 2, y, tw, th, 14 * u);
    g.fill();
    if (pal.accent) {
      g.fillStyle = pal.accent;
      g.beginPath();
      g.roundRect((w - tw) / 2 + 14 * u, y, tw - 28 * u, 3 * u, 1.5 * u);
      g.fill();
    }
    g.fillStyle = job.captionColor || 'white';
    txt.forEach((line, k) => g.fillText(line, w / 2, y + u * (31 + 36 * k)));
  }
  return c.toDataURL('image/jpeg', 0.957).split(',')[1];
}

async function run() {
  const b = await launch();
  try {
    if (['setup', 'check'].includes(mode)) {
      console.log('OK · Chromium ' + b.version());
      return;
    }
    const j = JSON.parse(fs.readFileSync(0, 'utf8'));
    const page = await b.newPage({ viewport: { width: j.width, height: j.height }, serviceWorkers: 'block' });
    let error;
    page.on('pageerror', (e) => { error = e; });
    const origin = 'https://templatevid.test';
    await page.route('**/*', (route) => {
      const url = new URL(route.request().url());
      const p = url.pathname;
      if (url.origin !== origin) return route.abort();
      if (p === '/') return route.fulfill({ body: fs.readFileSync(j.html), contentType: 'text/html; charset=utf-8' });
      if (!/^\/(core\/runtime|node_modules\/three)\/[a-z0-9_./-]+\.js$/i.test(p) || p.includes('..')) return route.abort();
      const f = path.join(p.startsWith('/core/') ? __dirname : root, p);
      if (!fs.existsSync(f)) return route.abort();
      let body = fs.readFileSync(f, 'utf8');
      if (p.endsWith('/stage.js')) {
        body = body.replace(
          j.aspect === '9:16' ? 'width: 1080, height: 1920' : 'width: 1920, height: 1080',
          'width: ' + j.width + ', height: ' + j.height
        );
      }
      return route.fulfill({ body, contentType: 'text/javascript; charset=utf-8' });
    });
    const publicProject = { ...j, audio: undefined, html: undefined, out: undefined };
    await page.addInitScript((project) => {
      window.TV = {
        project,
        style: project.style || null,
        palette: project.palette || (project.style && project.style.palette) || {},
        typography: project.typography || (project.style && project.style.typography) || {},
        pacing: project.pacing || (project.style && project.style.pacing) || {},
        audio: project.audioConfig || (project.style && project.style.audio) || {},
      };
    }, publicProject);
    await page.addInitScript(installCanvasTextHook);
    await page.goto(origin + '/?capture=1&aspect=' + j.aspect + '&hud=0');
    if (error) throw error;
    await page.waitForFunction(() => typeof window.render === 'function' && document.querySelector('#film,#explainer-canvas'));
    const { inspectLayout, checkCanvasTexts } = require('./layout.cjs');

    const auditFrame = async (t, label) => {
      await page.evaluate(async (tv) => {
        window.__tvCanvasTexts = [];
        await window.render(tv);
        await document.fonts.ready;
      }, t);
      if (error) throw error;
      const domIssues = await page.evaluate(inspectLayout);
      if (domIssues.length) {
        throw Error(`Kiểm tra chữ DOM tại ${t.toFixed(2)}s (${label}): ` + JSON.stringify(domIssues.slice(0, 3)));
      }
      const canvasEntries = await page.evaluate(() => window.__tvCanvasTexts || []);
      const canvasIssues = checkCanvasTexts(canvasEntries, { width: j.width, height: j.height });
      if (canvasIssues.length) {
        throw Error(`Kiểm tra chữ Canvas tại ${t.toFixed(2)}s (${label}): ` + JSON.stringify(canvasIssues.slice(0, 3)));
      }
    };

    const frame = async (t, audit = false, label = '') => {
      if (audit) {
        await auditFrame(t, label || 'mid');
      } else {
        await page.evaluate(async (tv) => {
          window.__tvCanvasTexts = [];
          await window.render(tv);
          await document.fonts.ready;
        }, t);
        if (error) throw error;
      }
      return Buffer.from(await page.evaluate(compose, t), 'base64');
    };

    const output = (file) => path.join(j.out, file);

    // Multi-timestamp DOM + Canvas audit (start / mid / end of each scene)
    const checkpoints = auditTimestamps(j.scenes, j.seconds);
    for (const cp of checkpoints) {
      await auditFrame(cp.t, cp.label);
      // Validate compose() bounds/wrapping at each checkpoint too
      await page.evaluate(compose, cp.t);
    }

    // Export representative mid-scene preview images
    for (let i = 0; i < j.scenes.length; i++) {
      const t = (j.scenes[i].start + (j.scenes[i + 1]?.start ?? j.seconds)) / 2;
      fs.writeFileSync(output('scene-' + (i + 1) + '.jpg'), await frame(t, false));
    }
    if (mode === 'review') return;

    const args = ['-nostdin', '-n', '-v', 'error', '-f', 'image2pipe', '-framerate', String(j.fps), '-vcodec', 'mjpeg', '-i', 'pipe:0'];
    if (j.audio) args.push('-i', j.audio, '-map', '0:v', '-map', '1:a:0', '-af', 'apad', '-c:a', 'aac', '-b:a', '160k');
    const tmp = output('partial-' + process.pid + '.mp4');
    const proc = spawn(
      'ffmpeg',
      [...args, '-t', String(j.seconds), '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp],
      { stdio: ['pipe', 'ignore', 'inherit'] }
    );
    const finished = once(proc, 'close');
    proc.stdin.on('error', (e) => { error = e; });
    try {
      for (let i = 0; i < Math.ceil(j.seconds * j.fps); i++) {
        const data = await frame(i / j.fps, false);
        if (!proc.stdin.write(data)) await once(proc.stdin, 'drain');
      }
      proc.stdin.end();
      if ((await finished)[0] !== 0) throw Error('FFmpeg không xuất được MP4');
      fs.renameSync(tmp, output('video.mp4'));
    } finally {
      if (proc.exitCode === null) proc.kill();
    }
  } finally {
    await b.close();
  }
}

run().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
