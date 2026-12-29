/**
 * TemplateVid · core/runtime/reflow.js
 * Deterministic dual-aspect (9:16 portrait <-> 16:9 landscape) layout reflow helpers.
 * Never stretches or distorts aspect ratio: portrait uses stacked layout, landscape uses split layout.
 */

export const BASE_SAFE_MARGINS = {
  '9:16': { width: 1080, height: 1920, safeX: 72, safeTop: 140, safeBottom: 220 },
  '16:9': { width: 1920, height: 1080, safeX: 96, safeTop: 72, safeBottom: 92 },
};

function evenInt(val, minVal = 180, maxVal = 3840) {
  const clamped = Math.max(minVal, Math.min(maxVal, Math.round(val)));
  return clamped % 2 === 0 ? clamped : Math.max(minVal, clamped - 1);
}

/**
 * Resolve even-pixel dimensions for target aspect while preserving resolution tier.
 * Example: 360x640 (9:16) <-> 640x360 (16:9), 1080x1920 <-> 1920x1080.
 */
export function resolveAspectDimensions(aspect, baseWidth = null, baseHeight = null) {
  const target = aspect === '16:9' ? '16:9' : '9:16';
  const defaultW = target === '9:16' ? 1080 : 1920;
  const defaultH = target === '9:16' ? 1920 : 1080;

  if (!Number.isFinite(baseWidth) || !Number.isFinite(baseHeight) || baseWidth <= 0 || baseHeight <= 0) {
    return { width: defaultW, height: defaultH };
  }
  const shortSide = Math.min(baseWidth, baseHeight);
  const scale = shortSide / 1080;
  const width = evenInt((target === '9:16' ? 1080 : 1920) * scale);
  const height = evenInt((target === '9:16' ? 1920 : 1080) * scale);
  return { width, height };
}

/**
 * Compute deterministic semantic layout boxes with true portrait/landscape reflow.
 * - Portrait (9:16): arrangement = "stack" (title top -> hero upper-mid -> detail lower-mid -> caption bottom)
 * - Landscape (16:9): arrangement = "split" (title top -> hero left, detail right -> caption bottom)
 */
export function computeReflowLayout(width, height, aspect = null) {
  if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) {
    throw new RangeError('computeReflowLayout requires positive finite width and height');
  }
  const inferred = aspect === '9:16' || aspect === '16:9' ? aspect : (height > width ? '9:16' : '16:9');
  const isPortrait = inferred === '9:16';
  const preset = BASE_SAFE_MARGINS[inferred];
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

  const titleBox = { x: safe.x, y: safe.y, w: safe.w, h: titleH };
  const captionBox = { x: safe.x, y: safe.bottom - captionH, w: safe.w, h: captionH };

  let heroBox;
  let detailBox;
  if (isPortrait) {
    const heroH = Math.round(contentH * 0.58);
    const detailH = Math.max(1, contentH - heroH - gap);
    heroBox = { x: safe.x, y: contentTop, w: safe.w, h: heroH };
    detailBox = { x: safe.x, y: contentTop + heroH + gap, w: safe.w, h: detailH };
  } else {
    const heroW = Math.round(safe.w * 0.56);
    const detailW = Math.max(1, safe.w - heroW - gap);
    heroBox = { x: safe.x, y: contentTop, w: heroW, h: contentH };
    detailBox = { x: safe.x + heroW + gap, y: contentTop, w: detailW, h: contentH };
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
    titleBox,
    heroBox,
    detailBox,
    captionBox,
    captionMaxWidth: Math.round(isPortrait ? Math.min(width * 0.84, 900 * unit) : Math.min(width * 0.78, 1280 * unit)),
    captionMaxCharsPerLine: isPortrait ? 36 : 52,
    captionMaxLines: 2,
  };
}

/**
 * Fit a source rectangle uniformly inside a target box without stretching or distorting.
 * Always guarantees scaleX === scaleY.
 */
export function fitContain(srcW, srcH, box) {
  if (!box || !Number.isFinite(srcW) || !Number.isFinite(srcH) || srcW <= 0 || srcH <= 0) {
    throw new RangeError('fitContain requires positive finite source dimensions and box');
  }
  const scale = Math.min(box.w / srcW, box.h / srcH);
  const w = srcW * scale;
  const h = srcH * scale;
  return {
    x: box.x + (box.w - w) * 0.5,
    y: box.y + (box.h - h) * 0.5,
    w,
    h,
    scale,
    scaleX: scale,
    scaleY: scale,
  };
}

/**
 * Lay out `count` cards cleanly inside `box` using aspect-aware column counts.
 */
export function layoutGrid(count, box, opts = {}) {
  const n = Math.max(0, Math.floor(count));
  if (n === 0) return [];
  const gap = Number.isFinite(opts.gap) ? opts.gap : 16;
  const isPortrait = box.h > box.w * 1.05;
  const cols = Number.isInteger(opts.cols) && opts.cols > 0 ? opts.cols : (isPortrait ? 1 : Math.min(2, n));
  const rows = Math.ceil(n / cols);
  const cellW = Math.max(1, (box.w - gap * (cols - 1)) / cols);
  const cellH = Math.max(1, (box.h - gap * (rows - 1)) / rows);
  const out = [];
  for (let i = 0; i < n; i++) {
    const r = Math.floor(i / cols);
    const c = i % cols;
    out.push({
      x: box.x + c * (cellW + gap),
      y: box.y + r * (cellH + gap),
      w: cellW,
      h: cellH,
      row: r,
      col: c,
    });
  }
  return out;
}
