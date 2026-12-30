const fs = require('fs');
const path = require('path');
const { spawn, execFileSync } = require('child_process');
const { once } = require('events');
const [root, mode] = process.argv.slice(2);
const mod = path.join(root, 'node_modules');
const pw = path.join(mod, 'playwright-core');
const { chromium } = require(pw);

function computeLayoutConfig(width, height, aspect) {
  const inferred = aspect === '9:16' || aspect === '16:9' ? aspect : (height > width ? '9:16' : '16:9');
  const isPortrait = inferred === '9:16';
  const preset = isPortrait
    ? { width: 1080, height: 1920, safeX: 72, safeTop: 140, safeBottom: 220 }
    : { width: 1920, height: 1080, safeX: 96, safeTop: 72, safeBottom: 92 };
  const sx = width / preset.width;
  const sy = height / preset.height;
  const safeLeft = Math.round(preset.safeX * sx);
  const safeRight = Math.round(preset.safeX * sx);
  const safeTop = Math.round(preset.safeTop * sy);
  const safeBottom = Math.round(preset.safeBottom * sy);
  const safe = {
    x: safeLeft,
    y: safeTop,
    left: safeLeft,
    top: safeTop,
    right: width - safeRight,
    bottom: height - safeBottom,
    w: Math.max(1, width - safeLeft - safeRight),
    h: Math.max(1, height - safeTop - safeBottom),
  };
  const unit = Math.min(width, height) / 720;
  const gap = Math.round((isPortrait ? 28 : 34) * unit);
  const titleH = Math.round(safe.h * (isPortrait ? 0.14 : 0.16));
  const captionH = Math.round(safe.h * (isPortrait ? 0.14 : 0.17));
  const contentTop = safe.y + titleH + gap;
  const contentBottom = safe.bottom - captionH - gap;
  const contentH = Math.max(1, contentBottom - contentTop);
  let heroBox;
  let detailBox;
  if (isPortrait) {
    const heroH = Math.round(contentH * 0.58);
    heroBox = { x: safe.x, y: contentTop, w: safe.w, h: heroH };
    detailBox = { x: safe.x, y: contentTop + heroH + gap, w: safe.w, h: Math.max(1, contentH - heroH - gap) };
  } else {
    const heroW = Math.round(safe.w * 0.56);
    heroBox = { x: safe.x, y: contentTop, w: heroW, h: contentH };
    detailBox = { x: safe.x + heroW + gap, y: contentTop, w: Math.max(1, safe.w - heroW - gap), h: contentH };
  }
  return {
    aspect: inferred,
    orientation: isPortrait ? 'portrait' : 'landscape',
    arrangement: isPortrait ? 'stack' : 'split',
    width,
    height,
    unit,
    fontScale: Number(unit.toFixed(4)),
    safe,
    titleBox: { x: safe.x, y: safe.y, w: safe.w, h: titleH },
    heroBox,
    detailBox,
    captionBox: { x: safe.x, y: safe.bottom - captionH, w: safe.w, h: captionH },
    captionMaxWidth: Math.round(isPortrait ? Math.min(width * 0.84, 900 * unit) : Math.min(width * 0.78, 1280 * unit)),
    captionMaxCharsPerLine: isPortrait ? 36 : 52,
    captionMaxLines: 2,
  };
}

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
  const offline = mode === 'setup-offline' || process.env.TEMPLATEVID_OFFLINE === '1';
  if (offline) {
    throw Error(
      'Chế độ ngoại tuyến (--offline): không tìm thấy Chrome/Edge hệ thống hoặc Chromium trong bộ nhớ đệm. ' +
      'Hãy cài Chrome/Edge, cung cấp PLAYWRIGHT_BROWSERS_PATH hoặc chạy setup khi có mạng.'
    );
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

function checkNoDistortion() {
  const job = window.TV.project;
  const canvas = document.querySelector('canvas#explainer-canvas,canvas#film');
  if (!canvas) throw Error('Không tìm thấy thẻ canvas#film hoặc canvas#explainer-canvas.');
  if (!(canvas.width > 0 && canvas.height > 0)) {
    throw Error('Kích thước buffer canvas không hợp lệ.');
  }
  const targetRatio = job.width / job.height;
  const bufRatio = canvas.width / canvas.height;
  if (Math.abs(bufRatio - targetRatio) > 0.02) {
    throw Error(
      `Phát hiện kéo méo tỷ lệ khung hình trên canvas (${canvas.width}x${canvas.height}, tỷ lệ ${bufRatio.toFixed(3)}) ` +
      `khác với khung đích ${job.width}x${job.height} (tỷ lệ ${targetRatio.toFixed(3)}).`
    );
  }
  const rect = canvas.getBoundingClientRect();
  if (rect.width > 0 && rect.height > 0) {
    const cssRatio = rect.width / rect.height;
    if (Math.abs(cssRatio - targetRatio) > 0.02) {
      throw Error(
        `Phát hiện kéo méo tỷ lệ khung hình CSS (${Math.round(rect.width)}x${Math.round(rect.height)}, tỷ lệ ${cssRatio.toFixed(3)}) ` +
        `khác với khung đích ${job.width}x${job.height} (tỷ lệ ${targetRatio.toFixed(3)}).`
      );
    }
  }
}

function compose(t) {
  const job = window.TV.project;
  const pal = window.TV.palette || job.palette || {};
  const typo = window.TV.typography || job.typography || {};
  const layout = window.TV.layout || {
    aspect: job.aspect,
    orientation: job.height > job.width ? 'portrait' : 'landscape',
    unit: Math.min(job.width, job.height) / 720,
    captionMaxWidth: Math.min(job.width * 0.82, 900 * (Math.min(job.width, job.height) / 720)),
  };
  const canvas = document.querySelector('canvas#explainer-canvas,canvas#film');
  const c = (window.TV.output ||= document.createElement('canvas'));
  c.width = job.width;
  c.height = job.height;
  const g = c.getContext('2d');
  const w = c.width;
  const h = c.height;
  const u = Math.min(w, h) / 720;
  const isPortrait = layout.orientation === 'portrait';

  function parseHexRgb(hex) {
    if (typeof hex !== 'string') return null;
    const m = /^#([0-9a-f]{6})$/i.exec(hex.trim());
    if (!m) return null;
    const n = parseInt(m[1], 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function relLum(rgb) {
    const ch = rgb.map((v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  }
  function contrastHex(hexA, hexB) {
    const a = parseHexRgb(hexA);
    const b = parseHexRgb(hexB);
    if (!a || !b) return 10;
    const la = relLum(a);
    const lb = relLum(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  }
  function pickHighlightColors() {
    const candidate = job.highlightBg || pal.accent || '#facc15';
    const bgHex = '#0c1428';
    const pill = contrastHex(candidate, bgHex) >= 3.0 ? candidate : '#facc15';
    const rgb = parseHexRgb(pill) || [250, 204, 21];
    const textCol = relLum(rgb) > 0.42 ? '#0f172a' : '#ffffff';
    return { pill, textCol };
  }

  if (canvas.id === 'explainer-canvas' && canvas.parentElement) {
    const bgCanvases = canvas.parentElement.querySelectorAll('canvas');
    for (const bg of bgCanvases) {
      if (bg !== canvas && bg.width > 0 && bg.height > 0) {
        g.drawImage(bg, 0, 0, w, h);
      }
    }
  }
  g.drawImage(canvas, 0, 0, w, h);
  let i = job.scenes.findLastIndex((s) => s.start <= t);
  if (i < 0) i = 0;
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
  const titleY = isPortrait ? h * 0.125 : h * 0.11;
  if (s.title) {
    const sz = (isPortrait ? 42 : 38) * u;
    const txt = lines(s.title, sz, titleWeight, w * 0.86);
    titleBottom = titleY + (txt.length - 1) * sz * 1.18 + sz * 0.65;
    g.fillStyle = job.titleColor || pal.text || '#171e32';
    txt.forEach((line, k) => g.fillText(line, w / 2, titleY + k * sz * 1.18));
  }

  window.__tvActiveSubtitle = null;
  const shouldDrawCaption = Boolean(s.caption) || job.burnSubtitles === true;
  const track = job.subtitleTrack;
  let activeCue = null;
  if (shouldDrawCaption && track && Array.isArray(track.cues) && track.cues.length > 0) {
    activeCue = track.cues.find((cItem) => t >= cItem.start && t <= cItem.end) || null;
  }

  const captionLimitW = layout.captionMaxWidth || Math.min(w * 0.82, 900 * u);
  const captionBottomY = isPortrait ? h * 0.905 : h * 0.935;

  if (activeCue && Array.isArray(activeCue.words) && activeCue.words.length > 0) {
    const sz = (isPortrait ? 27 : 26) * u;
    g.font = `${captionWeight} ${sz}px ${fontFamily}`;
    const spaceW = g.measureText(' ').width;
    const maxLineW = captionLimitW - 42 * u;

    // Wrap cue words into lines using measured widths
    const wrapped = [[]];
    let curW = 0;
    for (let wi = 0; wi < activeCue.words.length; wi++) {
      const wObj = activeCue.words[wi];
      const wTxt = String(wObj.word || '').normalize('NFC');
      const mW = g.measureText(wTxt).width;
      const item = { idx: wi, obj: wObj, text: wTxt, width: mW };
      const line = wrapped[wrapped.length - 1];
      if (line.length > 0 && curW + spaceW + mW > maxLineW) {
        wrapped.push([item]);
        curW = mW;
      } else {
        curW += (line.length > 0 ? spaceW : 0) + mW;
        line.push(item);
      }
    }
    const lineWidths = wrapped.map((ln) => ln.reduce((acc, it, idx) => acc + it.width + (idx > 0 ? spaceW : 0), 0));
    const tw = Math.min(w - 16 * u, Math.max(...lineWidths, 60 * u) + 46 * u);
    const lineStep = 38 * u;
    const th = wrapped.length * lineStep + 26 * u;
    const y = captionBottomY - th;
    if (tw > w || y < titleBottom + 8 * u) throw Error('Tiêu đề và phụ đề thiếu chỗ ở cảnh ' + (i + 1));

    // Identify active word index at time t (avoid blank gap between adjacent words)
    let activeWordIdx = activeCue.words.findIndex((wd) => t >= wd.start && t <= wd.end);
    if (activeWordIdx < 0) {
      for (let wi = activeCue.words.length - 1; wi >= 0; wi--) {
        if (t >= activeCue.words[wi].start) {
          activeWordIdx = wi;
          break;
        }
      }
      if (activeWordIdx < 0) activeWordIdx = 0;
    }

    const { pill, textCol } = pickHighlightColors();
    g.globalAlpha = 1;
    g.fillStyle = job.captionBg || 'rgba(12,20,40,0.88)';
    g.beginPath();
    g.roundRect((w - tw) / 2, y, tw, th, 14 * u);
    g.fill();

    // Accent top bar
    g.fillStyle = pill;
    g.beginPath();
    g.roundRect((w - tw) / 2 + 14 * u, y, Math.max(12 * u, tw - 28 * u), 3 * u, 1.5 * u);
    g.fill();

    g.textAlign = 'left';
    g.textBaseline = 'middle';
    const baseColor = job.captionColor || '#ffffff';
    const upcomingColor = 'rgba(255,255,255,0.68)';

    wrapped.forEach((ln, li) => {
      const lw = lineWidths[li];
      let cx = (w - lw) / 2;
      const cy = y + 13 * u + lineStep * (li + 0.5);
      for (let k = 0; k < ln.length; k++) {
        const it = ln[k];
        if (it.idx === activeWordIdx) {
          const padX = 5 * u;
          const pillH = 31 * u;
          g.fillStyle = pill;
          g.beginPath();
          g.roundRect(cx - padX, cy - pillH / 2, it.width + padX * 2, pillH, 6 * u);
          g.fill();
          g.fillStyle = textCol;
        } else if (it.idx < activeWordIdx) {
          g.fillStyle = baseColor;
        } else {
          g.fillStyle = upcomingColor;
        }
        g.fillText(it.text, cx, cy);
        cx += it.width + spaceW;
      }
    });

    window.__tvActiveSubtitle = {
      cueIndex: activeCue.index ?? null,
      wordIndex: activeWordIdx,
      word: activeCue.words[activeWordIdx]?.word ?? '',
      t,
      timingMode: activeCue.timingMode || track.timingMode || 'estimated',
    };
  } else if (s.caption) {
    const sz = (isPortrait ? 27 : 26) * u;
    const txt = lines(s.caption, sz, captionWeight, captionLimitW);
    const tw = Math.max(...txt.map((x) => g.measureText(x).width)) + 42 * u;
    const th = (txt.length * 36 + 26) * u;
    const y = captionBottomY - th;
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
    if (['setup', 'setup-offline', 'check'].includes(mode)) {
      console.log('OK · Chromium ' + b.version());
      return;
    }
    if (mode === 'svg2jpg') {
      const spec = JSON.parse(fs.readFileSync(0, 'utf8'));
      const width = Number(spec.width);
      const height = Number(spec.height);
      const items = Array.isArray(spec.items) ? spec.items : [];
      if (!(Number.isInteger(width) && width > 0 && Number.isInteger(height) && height > 0)) {
        throw Error('Kích thước svg2jpg không hợp lệ.');
      }
      const page = await b.newPage({ viewport: { width, height }, serviceWorkers: 'block' });
      await page.route('**/*', (route) => {
        const u = route.request().url();
        if (u.startsWith('data:') || u === 'about:blank') return route.continue();
        return route.abort();
      });
      for (const item of items) {
        const svgRaw = fs.readFileSync(item.svg, 'utf8');
        const doc =
          '<!doctype html><meta charset="utf-8"><style>' +
          'html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#000}' +
          'svg{display:block;width:100%;height:100%}</style>' +
          svgRaw;
        await page.setContent(doc, { waitUntil: 'load' });
        await page.evaluate(async () => {
          await document.fonts.ready;
        });
        await page.screenshot({ path: item.jpg, type: 'jpeg', quality: 92 });
      }
      return;
    }
    const j = JSON.parse(fs.readFileSync(0, 'utf8'));
    const layout = computeLayoutConfig(j.width, j.height, j.aspect);
    const page = await b.newPage({ viewport: { width: j.width, height: j.height }, serviceWorkers: 'block' });
    let error;
    page.on('pageerror', (e) => { error = e; });
    const origin = 'https://templatevid.test';
    const htmlDir = path.resolve(path.dirname(j.html));
    const rootResolved = path.resolve(root);
    const assetMime = {
      '.glb': 'model/gltf-binary',
      '.gltf': 'model/gltf+json; charset=utf-8',
      '.png': 'image/png',
      '.jpg': 'image/jpeg',
      '.jpeg': 'image/jpeg',
      '.webp': 'image/webp',
      '.svg': 'image/svg+xml; charset=utf-8',
      '.json': 'application/json; charset=utf-8',
    };
    await page.route('**/*', (route) => {
      const url = new URL(route.request().url());
      const p = url.pathname;
      if (url.origin !== origin) return route.abort();
      if (p === '/') return route.fulfill({ body: fs.readFileSync(j.html), contentType: 'text/html; charset=utf-8' });
      if (p.includes('..') || p.includes('\\') || p.includes('\0')) return route.abort();
      if (/^\/assets\/[a-z0-9_./-]+\.(?:glb|gltf|png|jpe?g|webp|svg|json)$/i.test(p)) {
        const assetPath = path.resolve(htmlDir, '.' + p);
        if (!assetPath.startsWith(htmlDir + path.sep) || !fs.existsSync(assetPath)) return route.abort();
        try {
          if (fs.lstatSync(assetPath).isSymbolicLink()) return route.abort();
          const realAsset = fs.realpathSync(assetPath);
          const realHtmlDir = fs.realpathSync(htmlDir);
          if (!realAsset.startsWith(realHtmlDir + path.sep) || !fs.statSync(realAsset).isFile()) return route.abort();
          const ext = path.extname(realAsset).toLowerCase();
          return route.fulfill({ body: fs.readFileSync(realAsset), contentType: assetMime[ext] || 'application/octet-stream' });
        } catch {
          return route.abort();
        }
      }
      if (/^\/node_modules\/three\/examples\/jsm\/libs\/draco\/[a-z0-9_.-]+\.(?:js|wasm)$/i.test(p)) {
        const dracoPath = path.resolve(rootResolved, '.' + p);
        if (!dracoPath.startsWith(rootResolved + path.sep) || !fs.existsSync(dracoPath)) return route.abort();
        try {
          if (fs.lstatSync(dracoPath).isSymbolicLink()) return route.abort();
          const ext = path.extname(dracoPath).toLowerCase();
          const contentType = ext === '.wasm' ? 'application/wasm' : 'text/javascript; charset=utf-8';
          return route.fulfill({ body: fs.readFileSync(dracoPath), contentType });
        } catch {
          return route.abort();
        }
      }
      if (!/^\/(core\/runtime|node_modules\/three)\/[a-z0-9_./-]+\.js$/i.test(p)) return route.abort();
      const f = path.join(p.startsWith('/core/') ? __dirname : root, p);
      if (!fs.existsSync(f)) return route.abort();
      let body = fs.readFileSync(f, 'utf8');
      if (p.endsWith('/stage.js')) {
        const isP = j.aspect === '9:16';
        const baseW = isP ? 1080 : 1920;
        const baseH = isP ? 1920 : 1080;
        const target = isP
          ? 'width: 1080, height: 1920, safeX: 72, safeTop: 140, safeBottom: 220'
          : 'width: 1920, height: 1080, safeX: 96, safeTop: 72, safeBottom: 92';
        const replacement =
          `width: ${j.width}, height: ${j.height}, ` +
          `safeX: ${Math.round((isP ? 72 : 96) * j.width / baseW)}, ` +
          `safeTop: ${Math.round((isP ? 140 : 72) * j.height / baseH)}, ` +
          `safeBottom: ${Math.round((isP ? 220 : 92) * j.height / baseH)}`;
        body = body.replace(target, replacement);
      }
      return route.fulfill({ body, contentType: 'text/javascript; charset=utf-8' });
    });
    const publicProject = { ...j, audio: undefined, html: undefined, out: undefined };
    const charList = Array.isArray(j.characters) ? j.characters : ((j.storyboard && Array.isArray(j.storyboard.characters)) ? j.storyboard.characters : []);
    const charMap = {};
    for (const ch of charList) {
      if (ch && ch.id) charMap[ch.id] = ch;
    }
    await page.addInitScript(({ project, layoutCfg, chars, cMap }) => {
      window.TV = {
        project,
        style: project.style || null,
        palette: project.palette || (project.style && project.style.palette) || {},
        typography: project.typography || (project.style && project.style.typography) || {},
        pacing: project.pacing || (project.style && project.style.pacing) || {},
        audio: project.audioConfig || (project.style && project.style.audio) || {},
        layout: layoutCfg,
        storyboard: project.storyboard || null,
        characters: { list: chars, map: cMap },
        subtitles: project.subtitleTrack || null,
      };
    }, { project: publicProject, layoutCfg: layout, chars: charList, cMap: charMap });
    await page.addInitScript(installCanvasTextHook);
    await page.goto(origin + '/?capture=1&aspect=' + j.aspect + '&hud=0');
    if (error) throw error;
    await page.waitForFunction(
      () => typeof window.render === 'function'
        && document.querySelector('#film,#explainer-canvas')
        && (!window.STAGE || window.READY === true),
      null,
      { timeout: 30000 }
    );
    const { inspectLayout, checkCanvasTexts } = require('./layout.cjs');

    function checkExplainerReadcheck(snap, label, t) {
      const issues = [];
      const edgePad = 14;
      const texts = Array.isArray(snap && snap.texts) ? snap.texts : [];
      const obstacles = Array.isArray(snap && snap.obstacles) ? snap.obstacles : [];
      for (const box of texts) {
        if ((box.alpha ?? 1) < 0.45) continue;
        if (box.x0 < edgePad || box.x1 > snap.width - edgePad || box.y0 < edgePad || box.y1 > snap.height - edgePad) {
          issues.push(`[t=${t.toFixed(2)}s ${label}] Text out of frame bounds: "${String(box.text || '').slice(0, 32)}" (${box.x0},${box.y0})-(${box.x1},${box.y1}) vs ${snap.width}x${snap.height}`);
        }
      }
      for (let a = 0; a < texts.length; a++) {
        for (let b = a + 1; b < texts.length; b++) {
          const ta = texts[a];
          const tb = texts[b];
          if ((ta.alpha ?? 1) < 0.55 || (tb.alpha ?? 1) < 0.55) continue;
          if (ta.role === 'stamp' || tb.role === 'stamp') continue;
          const ix0 = Math.max(ta.x0, tb.x0);
          const iy0 = Math.max(ta.y0, tb.y0);
          const ix1 = Math.min(ta.x1, tb.x1);
          const iy1 = Math.min(ta.y1, tb.y1);
          const inter = Math.max(0, ix1 - ix0) * Math.max(0, iy1 - iy0);
          if (inter <= 0) continue;
          const areaA = Math.max(1, (ta.x1 - ta.x0) * (ta.y1 - ta.y0));
          const areaB = Math.max(1, (tb.x1 - tb.x0) * (tb.y1 - tb.y0));
          const ratio = inter / Math.min(areaA, areaB);
          if (ratio > 0.32) {
            issues.push(`[t=${t.toFixed(2)}s ${label}] Text collision (${Math.round(ratio * 100)}%): "${String(ta.text || '').slice(0, 24)}" overlaps "${String(tb.text || '').slice(0, 24)}"`);
          }
        }
      }
      for (const box of texts) {
        if ((box.alpha ?? 1) < 0.55) continue;
        const textArea = Math.max(1, (box.x1 - box.x0) * (box.y1 - box.y0));
        for (const ob of obstacles) {
          if (ob.avoid === false || (ob.alpha ?? 1) < 0.25) continue;
          const ix0 = Math.max(box.x0, ob.x0);
          const iy0 = Math.max(box.y0, ob.y0);
          const ix1 = Math.min(box.x1, ob.x1);
          const iy1 = Math.min(box.y1, ob.y1);
          const inter = Math.max(0, ix1 - ix0) * Math.max(0, iy1 - iy0);
          if (inter <= 0) continue;
          const ratio = inter / textArea;
          if (ratio > 0.25) {
            const obLabel = ob.label ? ` "${ob.label}"` : '';
            issues.push(`[t=${t.toFixed(2)}s ${label}] Text overlaps 3D obstacle${obLabel} (${Math.round(ratio * 100)}%): "${String(box.text || '').slice(0, 32)}"`);
          }
        }
      }
      return issues;
    }

    // Guard against stretched/distorted canvas aspect ratio before auditing or encoding
    await page.evaluate(checkNoDistortion);

    const auditFrame = async (t, label) => {
      const snap = await page.evaluate(async (tv) => {
        window.__tvCanvasTexts = [];
        let rcSnap = null;
        if (typeof window.__EXPLAINER_READCHECK__ === 'function') {
          rcSnap = window.__EXPLAINER_READCHECK__(tv);
        } else {
          await window.render(tv);
        }
        await document.fonts.ready;
        return rcSnap;
      }, t);
      if (error) throw error;
      await page.evaluate(checkNoDistortion);
      const domIssues = await page.evaluate(inspectLayout);
      if (domIssues.length) {
        throw Error(`Kiểm tra chữ DOM tại ${t.toFixed(2)}s (${label}): ` + JSON.stringify(domIssues.slice(0, 3)));
      }
      if (snap) {
        const rcIssues = checkExplainerReadcheck(snap, label, t);
        if (rcIssues.length) {
          throw Error(`Kiểm tra readcheck tại ${t.toFixed(2)}s (${label}): ` + JSON.stringify(rcIssues.slice(0, 3)));
        }
      } else {
        const canvasEntries = await page.evaluate(() => window.__tvCanvasTexts || []);
        const canvasIssues = checkCanvasTexts(canvasEntries, { width: j.width, height: j.height });
        if (canvasIssues.length) {
          throw Error(`Kiểm tra chữ Canvas tại ${t.toFixed(2)}s (${label}): ` + JSON.stringify(canvasIssues.slice(0, 3)));
        }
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
