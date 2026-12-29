'use strict';

/**
 * Pure-JS layout checker for rendered DOM frames.
 *
 * Exports:
 *   - inspectLayout(options): standalone serializable function for page.evaluate(inspectLayout)
 *   - checkBoxes(input, options): pure geometry checker usable directly in Node tests
 */

function checkBoxes(input, options) {
  const opts = options && typeof options === 'object' ? options : {};
  const baseTol = typeof opts.tolerance === 'number' && Number.isFinite(opts.tolerance) ? opts.tolerance : 2;
  const overlapTol = typeof opts.overlapTolerance === 'number' && Number.isFinite(opts.overlapTolerance) ? opts.overlapTolerance : baseTol;
  const overflowTol = typeof opts.overflowTolerance === 'number' && Number.isFinite(opts.overflowTolerance) ? opts.overflowTolerance : baseTol;
  const offscreenTol = typeof opts.offscreenTolerance === 'number' && Number.isFinite(opts.offscreenTolerance) ? opts.offscreenTolerance : baseTol;
  const minRectSize = typeof opts.minRectSize === 'number' && Number.isFinite(opts.minRectSize) ? opts.minRectSize : 0.5;
  const minOverlapArea = typeof opts.minOverlapArea === 'number' && Number.isFinite(opts.minOverlapArea) ? opts.minOverlapArea : 0;

  function round2(n) {
    return Math.round(n * 100) / 100;
  }

  function formatRect(r) {
    return {
      left: round2(r.left),
      top: round2(r.top),
      right: round2(r.right),
      bottom: round2(r.bottom),
      width: round2(r.width),
      height: round2(r.height),
    };
  }

  function normalizeRect(r) {
    if (!r || typeof r !== 'object') return null;
    const left = typeof r.left === 'number' ? r.left : (typeof r.x === 'number' ? r.x : NaN);
    const top = typeof r.top === 'number' ? r.top : (typeof r.y === 'number' ? r.y : NaN);
    const right = typeof r.right === 'number'
      ? r.right
      : (typeof r.width === 'number' ? left + r.width : NaN);
    const bottom = typeof r.bottom === 'number'
      ? r.bottom
      : (typeof r.height === 'number' ? top + r.height : NaN);
    if (!Number.isFinite(left) || !Number.isFinite(top) || !Number.isFinite(right) || !Number.isFinite(bottom)) {
      return null;
    }
    const width = right - left;
    const height = bottom - top;
    return { left, top, right, bottom, width, height };
  }

  function normalizeRectList(list, fallback) {
    const src = Array.isArray(list) ? list : (fallback ? [fallback] : []);
    const out = [];
    for (let i = 0; i < src.length; i++) {
      const nr = normalizeRect(src[i]);
      if (nr && nr.width > minRectSize && nr.height > minRectSize) {
        out.push(nr);
      }
    }
    return out;
  }

  function normalizeViewport(vp) {
    if (!vp || typeof vp !== 'object') return null;
    const left = typeof vp.left === 'number' ? vp.left : (typeof vp.x === 'number' ? vp.x : 0);
    const top = typeof vp.top === 'number' ? vp.top : (typeof vp.y === 'number' ? vp.y : 0);
    const right = typeof vp.right === 'number'
      ? vp.right
      : (typeof vp.width === 'number' ? left + vp.width : NaN);
    const bottom = typeof vp.bottom === 'number'
      ? vp.bottom
      : (typeof vp.height === 'number' ? top + vp.height : NaN);
    if (!Number.isFinite(left) || !Number.isFinite(top) || !Number.isFinite(right) || !Number.isFinite(bottom)) {
      return null;
    }
    const width = right - left;
    const height = bottom - top;
    if (width <= 0 || height <= 0) return null;
    return { left, top, right, bottom, width, height };
  }

  function formatEdges(obj) {
    const parts = [];
    if (obj.left > 0) parts.push('left: ' + round2(obj.left) + 'px');
    if (obj.top > 0) parts.push('top: ' + round2(obj.top) + 'px');
    if (obj.right > 0) parts.push('right: ' + round2(obj.right) + 'px');
    if (obj.bottom > 0) parts.push('bottom: ' + round2(obj.bottom) + 'px');
    return parts.join(', ');
  }

  function labelOf(item) {
    return item.selector || item.id || 'element';
  }

  const normalizedInput = Array.isArray(input)
    ? { texts: input, boxes: [], viewport: null }
    : (input && typeof input === 'object' ? input : { texts: [], boxes: [], viewport: null });

  const viewport = normalizeViewport(opts.viewport || normalizedInput.viewport);
  const rawTexts = Array.isArray(normalizedInput.texts)
    ? normalizedInput.texts
    : (Array.isArray(normalizedInput.items) ? normalizedInput.items : []);
  const rawBoxes = Array.isArray(normalizedInput.boxes) ? normalizedInput.boxes : [];

  const texts = [];
  for (let i = 0; i < rawTexts.length; i++) {
    const raw = rawTexts[i];
    if (!raw || typeof raw !== 'object') continue;
    if (raw.hidden === true || raw.ignore === true || raw.ignored === true) continue;

    const rects = normalizeRectList(raw.rects, raw.rect || raw);
    if (rects.length === 0) continue;

    const overlapRects = Array.isArray(raw.overlapRects)
      ? normalizeRectList(raw.overlapRects)
      : rects;
    const offscreenRects = Array.isArray(raw.offscreenRects)
      ? normalizeRectList(raw.offscreenRects)
      : rects;

    const id = raw.id !== undefined && raw.id !== null ? String(raw.id) : ('text-' + i);
    const groupId = raw.groupId !== undefined && raw.groupId !== null ? String(raw.groupId) : id;
    const selector = typeof raw.selector === 'string' && raw.selector ? raw.selector : id;
    const text = typeof raw.text === 'string' ? raw.text : '';
    const containers = Array.isArray(raw.containers) ? raw.containers : [];

    texts.push({ id, groupId, selector, text, rects, overlapRects, offscreenRects, containers });
  }

  const issues = [];

  // 1. Detect overlaps between visible text items
  for (let i = 0; i < texts.length; i++) {
    const a = texts[i];
    if (a.overlapRects.length === 0) continue;
    for (let j = i + 1; j < texts.length; j++) {
      const b = texts[j];
      if (b.overlapRects.length === 0) continue;
      if (a.id === b.id || a.groupId === b.groupId) continue;

      let best = null;
      for (let ri = 0; ri < a.overlapRects.length; ri++) {
        const ra = a.overlapRects[ri];
        for (let rj = 0; rj < b.overlapRects.length; rj++) {
          const rb = b.overlapRects[rj];
          const left = Math.max(ra.left, rb.left);
          const top = Math.max(ra.top, rb.top);
          const right = Math.min(ra.right, rb.right);
          const bottom = Math.min(ra.bottom, rb.bottom);
          const width = right - left;
          const height = bottom - top;
          if (width > overlapTol && height > overlapTol) {
            const area = width * height;
            if (area > minOverlapArea && (!best || area > best.area)) {
              best = {
                ra,
                rb,
                left,
                top,
                right,
                bottom,
                width,
                height,
                area,
              };
            }
          }
        }
      }

      if (best) {
        issues.push({
          type: 'overlap',
          message: 'Text overlap between ' + labelOf(a) + ' and ' + labelOf(b) +
            ' (' + round2(best.width) + 'x' + round2(best.height) + 'px)',
          a: {
            id: a.id,
            selector: a.selector,
            text: a.text,
            rect: formatRect(best.ra),
          },
          b: {
            id: b.id,
            selector: b.selector,
            text: b.text,
            rect: formatRect(best.rb),
          },
          overlap: {
            left: round2(best.left),
            top: round2(best.top),
            right: round2(best.right),
            bottom: round2(best.bottom),
            width: round2(best.width),
            height: round2(best.height),
            area: round2(best.area),
          },
        });
      }
    }
  }

  // 2. Detect text overflowing containing boxes
  const reportedBoxIds = new Set();
  for (let i = 0; i < texts.length; i++) {
    const item = texts[i];
    const reportedMax = { left: 0, top: 0, right: 0, bottom: 0 };

    for (let ci = 0; ci < item.containers.length; ci++) {
      const container = item.containers[ci];
      if (!container || typeof container !== 'object') continue;
      if (container.hidden === true || container.ignore === true || container.ignored === true) continue;

      const boxRect = normalizeRect(container.rect || container);
      if (!boxRect || boxRect.width <= minRectSize || boxRect.height <= minRectSize) continue;

      let maxLeft = 0;
      let maxTop = 0;
      let maxRight = 0;
      let maxBottom = 0;
      let worstRect = null;
      let worstScore = 0;

      for (let ri = 0; ri < item.rects.length; ri++) {
        const r = item.rects[ri];
        const ovL = container.checkX === false ? 0 : Math.max(0, boxRect.left - r.left);
        const ovT = container.checkY === false ? 0 : Math.max(0, boxRect.top - r.top);
        const ovR = container.checkX === false ? 0 : Math.max(0, r.right - boxRect.right);
        const ovB = container.checkY === false ? 0 : Math.max(0, r.bottom - boxRect.bottom);
        if (ovL > maxLeft) maxLeft = ovL;
        if (ovT > maxTop) maxTop = ovT;
        if (ovR > maxRight) maxRight = ovR;
        if (ovB > maxBottom) maxBottom = ovB;
        const score = Math.max(ovL, ovT, ovR, ovB);
        if (score > worstScore) {
          worstScore = score;
          worstRect = r;
        }
      }

      const eLeft = maxLeft > overflowTol ? maxLeft : 0;
      const eTop = maxTop > overflowTol ? maxTop : 0;
      const eRight = maxRight > overflowTol ? maxRight : 0;
      const eBottom = maxBottom > overflowTol ? maxBottom : 0;
      const eMax = Math.max(eLeft, eTop, eRight, eBottom);

      if (eMax > 0 && worstRect) {
        const hasNewExcursion =
          (eLeft > 0 && eLeft > reportedMax.left + overflowTol) ||
          (eTop > 0 && eTop > reportedMax.top + overflowTol) ||
          (eRight > 0 && eRight > reportedMax.right + overflowTol) ||
          (eBottom > 0 && eBottom > reportedMax.bottom + overflowTol);

        if (!hasNewExcursion) continue;

        if (eLeft > reportedMax.left) reportedMax.left = eLeft;
        if (eTop > reportedMax.top) reportedMax.top = eTop;
        if (eRight > reportedMax.right) reportedMax.right = eRight;
        if (eBottom > reportedMax.bottom) reportedMax.bottom = eBottom;

        const boxId = container.id !== undefined && container.id !== null ? String(container.id) : ('box-' + i + '-' + ci);
        const boxSelector = typeof container.selector === 'string' && container.selector ? container.selector : boxId;
        reportedBoxIds.add(boxId);

        const ovObj = {
          left: round2(eLeft),
          top: round2(eTop),
          right: round2(eRight),
          bottom: round2(eBottom),
          max: round2(eMax),
        };

        issues.push({
          type: 'overflow',
          message: 'Text overflows box ' + boxSelector + ' (' + formatEdges(ovObj) + ')',
          box: {
            id: boxId,
            selector: boxSelector,
            rect: formatRect(boxRect),
            clipped: Boolean(container.clipped),
          },
          target: {
            id: item.id,
            selector: item.selector,
            text: item.text,
            rect: formatRect(worstRect),
          },
          overflow: ovObj,
        });
      }
    }
  }

  // 2b. Standalone box overflow checks (contentRects or scrollWidth/scrollHeight)
  for (let i = 0; i < rawBoxes.length; i++) {
    const box = rawBoxes[i];
    if (!box || typeof box !== 'object') continue;
    if (box.hidden === true || box.ignore === true || box.ignored === true) continue;

    const boxId = box.id !== undefined && box.id !== null ? String(box.id) : ('standalone-box-' + i);
    if (reportedBoxIds.has(boxId)) continue;

    const boxSelector = typeof box.selector === 'string' && box.selector ? box.selector : boxId;
    const boxRect = normalizeRect(box.rect || box);

    const contentRects = normalizeRectList(box.contentRects, box.contentRect);
    if (boxRect && boxRect.width > minRectSize && boxRect.height > minRectSize && contentRects.length > 0) {
      let maxLeft = 0;
      let maxTop = 0;
      let maxRight = 0;
      let maxBottom = 0;
      let worstRect = null;
      let worstScore = 0;

      for (let ri = 0; ri < contentRects.length; ri++) {
        const r = contentRects[ri];
        const ovL = Math.max(0, boxRect.left - r.left);
        const ovT = Math.max(0, boxRect.top - r.top);
        const ovR = Math.max(0, r.right - boxRect.right);
        const ovB = Math.max(0, r.bottom - boxRect.bottom);
        if (ovL > maxLeft) maxLeft = ovL;
        if (ovT > maxTop) maxTop = ovT;
        if (ovR > maxRight) maxRight = ovR;
        if (ovB > maxBottom) maxBottom = ovB;
        const score = Math.max(ovL, ovT, ovR, ovB);
        if (score > worstScore) {
          worstScore = score;
          worstRect = r;
        }
      }

      const eLeft = maxLeft > overflowTol ? maxLeft : 0;
      const eTop = maxTop > overflowTol ? maxTop : 0;
      const eRight = maxRight > overflowTol ? maxRight : 0;
      const eBottom = maxBottom > overflowTol ? maxBottom : 0;
      const eMax = Math.max(eLeft, eTop, eRight, eBottom);

      if (eMax > 0 && worstRect) {
        reportedBoxIds.add(boxId);
        const ovObj = {
          left: round2(eLeft),
          top: round2(eTop),
          right: round2(eRight),
          bottom: round2(eBottom),
          max: round2(eMax),
        };
        issues.push({
          type: 'overflow',
          message: 'Content overflows box ' + boxSelector + ' (' + formatEdges(ovObj) + ')',
          box: {
            id: boxId,
            selector: boxSelector,
            rect: formatRect(boxRect),
            clipped: Boolean(box.clipped),
          },
          target: {
            id: boxId,
            selector: boxSelector,
            text: typeof box.text === 'string' ? box.text : '',
            rect: formatRect(worstRect),
          },
          overflow: ovObj,
        });
        continue;
      }
    }

    const scrollOverflowRight =
      typeof box.scrollWidth === 'number' && typeof box.clientWidth === 'number' && box.clientWidth > 0
        ? Math.max(0, box.scrollWidth - box.clientWidth)
        : 0;
    const scrollOverflowBottom =
      typeof box.scrollHeight === 'number' && typeof box.clientHeight === 'number' && box.clientHeight > 0
        ? Math.max(0, box.scrollHeight - box.clientHeight)
        : 0;

    const eRight = scrollOverflowRight > overflowTol ? scrollOverflowRight : 0;
    const eBottom = scrollOverflowBottom > overflowTol ? scrollOverflowBottom : 0;
    const eMax = Math.max(eRight, eBottom);

    if (eMax > 0) {
      reportedBoxIds.add(boxId);
      const ovObj = {
        left: 0,
        top: 0,
        right: round2(eRight),
        bottom: round2(eBottom),
        max: round2(eMax),
      };
      const fallbackRect = boxRect
        ? formatRect(boxRect)
        : { left: 0, top: 0, right: round2(box.clientWidth || 0), bottom: round2(box.clientHeight || 0), width: round2(box.clientWidth || 0), height: round2(box.clientHeight || 0) };
      issues.push({
        type: 'overflow',
        message: 'Text overflows box ' + boxSelector + ' (' + formatEdges(ovObj) + ')',
        box: {
          id: boxId,
          selector: boxSelector,
          rect: fallbackRect,
          clipped: Boolean(box.clipped),
        },
        target: {
          id: boxId,
          selector: boxSelector,
          text: typeof box.text === 'string' ? box.text : '',
          rect: fallbackRect,
        },
        overflow: ovObj,
      });
    }
  }

  // 3. Detect offscreen visible text
  if (viewport) {
    const vpFormatted = formatRect(viewport);
    for (let i = 0; i < texts.length; i++) {
      const item = texts[i];
      if (item.offscreenRects.length === 0) continue;

      let maxLeft = 0;
      let maxTop = 0;
      let maxRight = 0;
      let maxBottom = 0;
      let worstRect = null;
      let worstScore = 0;

      for (let ri = 0; ri < item.offscreenRects.length; ri++) {
        const r = item.offscreenRects[ri];
        const offL = Math.max(0, viewport.left - r.left);
        const offT = Math.max(0, viewport.top - r.top);
        const offR = Math.max(0, r.right - viewport.right);
        const offB = Math.max(0, r.bottom - viewport.bottom);
        if (offL > maxLeft) maxLeft = offL;
        if (offT > maxTop) maxTop = offT;
        if (offR > maxRight) maxRight = offR;
        if (offB > maxBottom) maxBottom = offB;
        const score = Math.max(offL, offT, offR, offB);
        if (score > worstScore) {
          worstScore = score;
          worstRect = r;
        }
      }

      const eLeft = maxLeft > offscreenTol ? maxLeft : 0;
      const eTop = maxTop > offscreenTol ? maxTop : 0;
      const eRight = maxRight > offscreenTol ? maxRight : 0;
      const eBottom = maxBottom > offscreenTol ? maxBottom : 0;
      const eMax = Math.max(eLeft, eTop, eRight, eBottom);

      if (eMax > 0 && worstRect) {
        const offObj = {
          left: round2(eLeft),
          top: round2(eTop),
          right: round2(eRight),
          bottom: round2(eBottom),
          max: round2(eMax),
        };
        issues.push({
          type: 'offscreen',
          message: 'Text extends offscreen on ' + labelOf(item) + ' (' + formatEdges(offObj) + ')',
          target: {
            id: item.id,
            selector: item.selector,
            text: item.text,
            rect: formatRect(worstRect),
          },
          viewport: vpFormatted,
          offscreen: offObj,
        });
      }
    }
  }

  return issues;
}

/**
 * Standalone serializable DOM layout inspector for page.evaluate(inspectLayout).
 * Contains zero outer-scope references or closures.
 */
function inspectLayout(options) {
  if (typeof document === 'undefined' || !document.documentElement) {
    return [];
  }

  const opts = options && typeof options === 'object' ? options : {};
  const baseTol = typeof opts.tolerance === 'number' && Number.isFinite(opts.tolerance) ? opts.tolerance : 2;
  const overlapTol = typeof opts.overlapTolerance === 'number' && Number.isFinite(opts.overlapTolerance) ? opts.overlapTolerance : baseTol;
  const overflowTol = typeof opts.overflowTolerance === 'number' && Number.isFinite(opts.overflowTolerance) ? opts.overflowTolerance : baseTol;
  const offscreenTol = typeof opts.offscreenTolerance === 'number' && Number.isFinite(opts.offscreenTolerance) ? opts.offscreenTolerance : baseTol;
  const minRectSize = typeof opts.minRectSize === 'number' && Number.isFinite(opts.minRectSize) ? opts.minRectSize : 0.5;
  const minOverlapArea = typeof opts.minOverlapArea === 'number' && Number.isFinite(opts.minOverlapArea) ? opts.minOverlapArea : 0;

  const NON_VISUAL_TAGS = new Set([
    'SCRIPT',
    'STYLE',
    'NOSCRIPT',
    'TEMPLATE',
    'HEAD',
    'META',
    'LINK',
    'TITLE',
    'DEFS',
    'METADATA',
    'DESC',
    'CLIPPATH',
    'MASK',
    'PATTERN',
    'SYMBOL',
    'OPTION',
    'OPTGROUP',
  ]);
  const SVG_NS = 'http://www.w3.org/2000/svg';

  const getComputed = typeof window !== 'undefined' && typeof window.getComputedStyle === 'function'
    ? window.getComputedStyle.bind(window)
    : (typeof getComputedStyle === 'function' ? getComputedStyle : null);

  if (!getComputed) return [];

  const styleCache = new Map();
  const rectCache = new Map();
  const selectorCache = new Map();
  const idCache = new Map();
  const ancestorBlockCache = new Map();
  let nextElId = 1;

  function round2(n) {
    return Math.round(n * 100) / 100;
  }

  function formatRect(r) {
    return {
      left: round2(r.left),
      top: round2(r.top),
      right: round2(r.right),
      bottom: round2(r.bottom),
      width: round2(r.width),
      height: round2(r.height),
    };
  }

  function normalizeRect(r) {
    if (!r || typeof r !== 'object') return null;
    const left = typeof r.left === 'number' ? r.left : (typeof r.x === 'number' ? r.x : NaN);
    const top = typeof r.top === 'number' ? r.top : (typeof r.y === 'number' ? r.y : NaN);
    const right = typeof r.right === 'number'
      ? r.right
      : (typeof r.width === 'number' ? left + r.width : NaN);
    const bottom = typeof r.bottom === 'number'
      ? r.bottom
      : (typeof r.height === 'number' ? top + r.height : NaN);
    if (!Number.isFinite(left) || !Number.isFinite(top) || !Number.isFinite(right) || !Number.isFinite(bottom)) {
      return null;
    }
    return { left, top, right, bottom, width: right - left, height: bottom - top };
  }

  function normalizeViewport(vp) {
    if (!vp || typeof vp !== 'object') return null;
    const left = typeof vp.left === 'number' ? vp.left : (typeof vp.x === 'number' ? vp.x : 0);
    const top = typeof vp.top === 'number' ? vp.top : (typeof vp.y === 'number' ? vp.y : 0);
    const right = typeof vp.right === 'number'
      ? vp.right
      : (typeof vp.width === 'number' ? left + vp.width : NaN);
    const bottom = typeof vp.bottom === 'number'
      ? vp.bottom
      : (typeof vp.height === 'number' ? top + vp.height : NaN);
    if (!Number.isFinite(left) || !Number.isFinite(top) || !Number.isFinite(right) || !Number.isFinite(bottom)) {
      return null;
    }
    const width = right - left;
    const height = bottom - top;
    if (width <= 0 || height <= 0) return null;
    return { left, top, right, bottom, width, height };
  }

  function getStyle(el) {
    let cs = styleCache.get(el);
    if (!cs) {
      cs = getComputed(el) || {};
      styleCache.set(el, cs);
    }
    return cs;
  }

  function getRect(el) {
    if (rectCache.has(el)) return rectCache.get(el);
    const raw = typeof el.getBoundingClientRect === 'function' ? el.getBoundingClientRect() : null;
    const nr = normalizeRect(raw);
    rectCache.set(el, nr);
    return nr;
  }

  function getElementId(el) {
    let id = idCache.get(el);
    if (!id) {
      id = 'el-' + (nextElId++);
      idCache.set(el, id);
    }
    return id;
  }

  function getSelector(el) {
    if (selectorCache.has(el)) return selectorCache.get(el);
    const parts = [];
    let cur = el;
    let depth = 0;
    while (cur && cur.nodeType === 1 && depth < 3) {
      const tag = cur.tagName ? String(cur.tagName).toLowerCase() : 'el';
      let seg = tag;
      if (cur.id) {
        seg += '#' + cur.id;
        parts.unshift(seg);
        break;
      }
      if (typeof cur.className === 'string' && cur.className.trim()) {
        const classes = cur.className.trim().split(/\s+/).slice(0, 2);
        if (classes.length > 0) seg += '.' + classes.join('.');
      }
      if (cur.parentElement && cur.parentElement.children && cur.parentElement.children.length > 1) {
        let sameTagIndex = 0;
        let sameTagCount = 0;
        const siblings = cur.parentElement.children;
        for (let i = 0; i < siblings.length; i++) {
          if (siblings[i].tagName === cur.tagName) {
            sameTagCount++;
            if (siblings[i] === cur) sameTagIndex = sameTagCount;
          }
        }
        if (sameTagCount > 1 && sameTagIndex > 0) {
          seg += ':nth-of-type(' + sameTagIndex + ')';
        }
      }
      parts.unshift(seg);
      if (tag === 'body' || tag === 'html') break;
      cur = cur.parentElement;
      depth++;
    }
    const sel = parts.join(' > ') || 'element';
    selectorCache.set(el, sel);
    return sel;
  }

  function isClipOverflow(val) {
    return val === 'hidden' || val === 'clip' || val === 'scroll' || val === 'auto';
  }

  function parsePx(val) {
    const n = parseFloat(val);
    return Number.isFinite(n) ? n : 0;
  }

  function isAncestorBlocked(el) {
    if (!el || el.nodeType !== 1) return false;
    if (ancestorBlockCache.has(el)) return ancestorBlockCache.get(el);

    let blocked = false;
    const tag = el.tagName ? String(el.tagName).toUpperCase() : '';
    if (NON_VISUAL_TAGS.has(tag)) {
      blocked = true;
    } else if (el.hidden === true || (typeof el.hasAttribute === 'function' && el.hasAttribute('hidden'))) {
      blocked = true;
    } else if (typeof el.hasAttribute === 'function' && el.hasAttribute('data-tv-ignore')) {
      const ignoreVal = typeof el.getAttribute === 'function' ? el.getAttribute('data-tv-ignore') : '';
      if (ignoreVal !== 'false') blocked = true;
    }

    if (!blocked) {
      const cs = getStyle(el);
      if (cs.display === 'none' || cs.contentVisibility === 'hidden') {
        blocked = true;
      } else if (cs.opacity !== undefined && cs.opacity !== '' && parseFloat(cs.opacity) <= 0.01) {
        blocked = true;
      } else if (
        typeof cs.clip === 'string' &&
        /^rect\(\s*0(?:px)?[,\s]+0(?:px)?[,\s]+0(?:px)?[,\s]+0(?:px)?\s*\)$/i.test(cs.clip.trim())
      ) {
        blocked = true;
      } else if (
        typeof cs.clipPath === 'string' &&
        (/inset\(\s*(?:50|100)%/.test(cs.clipPath) ||
          /polygon\(\s*0(?:px)?\s+0(?:px)?\s*,\s*0(?:px)?\s+0(?:px)?/.test(cs.clipPath))
      ) {
        blocked = true;
      } else if (el !== document.body && el !== document.documentElement) {
        const clipX = isClipOverflow(cs.overflowX || cs.overflow);
        const clipY = isClipOverflow(cs.overflowY || cs.overflow);
        if (clipX || clipY) {
          const r = getRect(el);
          if (r) {
            if ((clipX && r.width <= minRectSize) || (clipY && r.height <= minRectSize)) {
              blocked = true;
            } else if (
              clipX &&
              clipY &&
              r.width <= 1.5 &&
              r.height <= 1.5 &&
              (cs.position === 'absolute' || cs.position === 'fixed')
            ) {
              blocked = true;
            }
          }
        }
      }
    }

    if (!blocked && el.parentElement) {
      blocked = isAncestorBlocked(el.parentElement);
    }

    ancestorBlockCache.set(el, blocked);
    return blocked;
  }

  function isTextElementHidden(el) {
    if (!el || el.nodeType !== 1) return true;
    if (isAncestorBlocked(el)) return true;
    const cs = getStyle(el);
    if (cs.visibility === 'hidden' || cs.visibility === 'collapse') return true;
    if (cs.fontSize !== undefined && cs.fontSize !== '' && parseFloat(cs.fontSize) === 0) return true;
    return false;
  }

  function findTextOwner(el) {
    let cur = el;
    while (cur && cur.nodeType === 1 && cur !== document.body && cur !== document.documentElement) {
      const tag = cur.tagName ? String(cur.tagName).toUpperCase() : '';
      if (cur.namespaceURI === SVG_NS && (tag === 'TSPAN' || tag === 'TEXTPATH' || tag === 'A')) {
        if (cur.parentElement) {
          cur = cur.parentElement;
          continue;
        }
      }
      const cs = getStyle(cur);
      const disp = cs.display || '';
      const isInline = disp === 'inline' || disp === 'contents';
      if (!isInline) return cur;
      if (cs.position && cs.position !== 'static') return cur;
      if (cs.transform && cs.transform !== 'none') return cur;
      if (
        parsePx(cs.marginLeft) < -0.5 ||
        parsePx(cs.marginRight) < -0.5 ||
        parsePx(cs.marginTop) < -0.5 ||
        parsePx(cs.marginBottom) < -0.5
      ) {
        return cur;
      }
      cur = cur.parentElement;
    }
    return cur || el;
  }

  function clipRectList(rects, clipBox, clipX, clipY) {
    const out = [];
    for (let i = 0; i < rects.length; i++) {
      const r = rects[i];
      const left = clipX ? Math.max(r.left, clipBox.left) : r.left;
      const right = clipX ? Math.min(r.right, clipBox.right) : r.right;
      const top = clipY ? Math.max(r.top, clipBox.top) : r.top;
      const bottom = clipY ? Math.min(r.bottom, clipBox.bottom) : r.bottom;
      const width = right - left;
      const height = bottom - top;
      if (width > minRectSize && height > minRectSize) {
        out.push({ left, top, right, bottom, width, height });
      }
    }
    return out;
  }

  function createsFixedContainingBlock(cs) {
    if (cs.transform && cs.transform !== 'none') return true;
    if (cs.filter && cs.filter !== 'none') return true;
    if (cs.perspective && cs.perspective !== 'none') return true;
    if (typeof cs.willChange === 'string' && /\b(?:transform|perspective|filter)\b/.test(cs.willChange)) {
      return true;
    }
    return false;
  }

  function truncateText(str) {
    const cleaned = String(str || '').replace(/\s+/g, ' ').trim();
    return cleaned.length > 80 ? cleaned.slice(0, 77) + '...' : cleaned;
  }

  const vw = (typeof window !== 'undefined' && typeof window.innerWidth === 'number' && window.innerWidth > 0)
    ? window.innerWidth
    : (document.documentElement.clientWidth || 0);
  const vh = (typeof window !== 'undefined' && typeof window.innerHeight === 'number' && window.innerHeight > 0)
    ? window.innerHeight
    : (document.documentElement.clientHeight || 0);
  const viewport = normalizeViewport(opts.viewport || { left: 0, top: 0, width: vw, height: vh });

  // Collect visible text rects grouped by text owner element
  const root = document.body || document.documentElement;
  const showText = typeof NodeFilter !== 'undefined' && NodeFilter.SHOW_TEXT ? NodeFilter.SHOW_TEXT : 4;
  const walker = document.createTreeWalker(root, showText);
  const ownerGroups = new Map();

  let node = walker.nextNode();
  while (node) {
    const rawText = node.nodeValue;
    if (rawText && /\S/.test(rawText)) {
      const parentEl = node.parentElement;
      if (parentEl && !isTextElementHidden(parentEl)) {
        const ownerEl = findTextOwner(parentEl);
        if (ownerEl && !isAncestorBlocked(ownerEl)) {
          const start = rawText.search(/\S/);
          let end = rawText.length;
          while (end > start && /\s/.test(rawText.charAt(end - 1))) {
            end--;
          }
          const range = document.createRange();
          range.setStart(node, start);
          range.setEnd(node, end);
          const rawClientRects = range.getClientRects();

          const ownerBox = getRect(ownerEl);
          const canTrimLeading = Boolean(
            ownerEl !== document.body &&
            ownerEl !== document.documentElement &&
            ownerEl.namespaceURI !== SVG_NS &&
            ownerBox &&
            ownerBox.height > minRectSize &&
            typeof ownerEl.clientHeight === 'number' &&
            typeof ownerEl.scrollHeight === 'number' &&
            ownerEl.clientHeight > 0 &&
            ownerEl.scrollHeight > 0 &&
            ownerEl.scrollHeight <= ownerEl.clientHeight + overflowTol
          );

          const lineRects = [];
          for (let i = 0; i < rawClientRects.length; i++) {
            const nr = normalizeRect(rawClientRects[i]);
            if (!nr || nr.width <= minRectSize || nr.height <= minRectSize) continue;
            if (canTrimLeading) {
              const maxLead = Math.max(4, nr.height * 0.18);
              let top = nr.top;
              let bottom = nr.bottom;
              if (top < ownerBox.top && (ownerBox.top - top) <= maxLead) {
                top = ownerBox.top;
              }
              if (bottom > ownerBox.bottom && (bottom - ownerBox.bottom) <= maxLead) {
                bottom = ownerBox.bottom;
              }
              const h = bottom - top;
              if (h > minRectSize) {
                lineRects.push({ left: nr.left, top, right: nr.right, bottom, width: nr.width, height: h });
              }
            } else {
              lineRects.push(nr);
            }
          }

          if (lineRects.length > 0) {
            let group = ownerGroups.get(ownerEl);
            if (!group) {
              group = {
                el: ownerEl,
                id: getElementId(ownerEl),
                selector: getSelector(ownerEl),
                rects: [],
                textParts: [],
              };
              ownerGroups.set(ownerEl, group);
            }
            for (let i = 0; i < lineRects.length; i++) {
              group.rects.push(lineRects[i]);
            }
            group.textParts.push(rawText.slice(start, end));
          }
        }
      }
    }
    node = walker.nextNode();
  }

  // Build text items + containers + scroll-overflow fallback boxes
  const texts = [];
  const boxes = [];

  ownerGroups.forEach(function (group) {
    const ownerEl = group.el;
    const textSnippet = truncateText(group.textParts.join(' '));
    let overlapRects = group.rects;
    let offscreenRects = group.rects;
    const containers = [];

    let cur = ownerEl;
    let prev = null;
    let crossedOutOfFlow = false;
    let crossedFixed = false;

    while (cur && cur.nodeType === 1 && cur !== document.body && cur !== document.documentElement) {
      if (prev) {
        const prevStyle = getStyle(prev);
        if (prevStyle.position === 'absolute') {
          crossedOutOfFlow = true;
        } else if (prevStyle.position === 'fixed') {
          crossedOutOfFlow = true;
          crossedFixed = true;
        }
      }

      const cs = getStyle(cur);
      if (crossedFixed && !createsFixedContainingBlock(cs)) {
        prev = cur;
        cur = cur.parentElement;
        continue;
      }

      const disp = cs.display || '';
      const isInline = disp === 'inline' || disp === 'contents';
      const tag = cur.tagName ? String(cur.tagName).toUpperCase() : '';
      const isSkipSvg = cur.namespaceURI === SVG_NS && tag !== 'SVG';

      if (!isInline && !isSkipSvg) {
        const rawBox = getRect(cur);
        if (rawBox && rawBox.width > minRectSize && rawBox.height > minRectSize) {
          const clipX = isClipOverflow(cs.overflowX || cs.overflow);
          const clipY = isClipOverflow(cs.overflowY || cs.overflow);
          const clipped = clipX || clipY;

          let boxRect = rawBox;
          if (clipped) {
            const bl = parsePx(cs.borderLeftWidth);
            const bt = parsePx(cs.borderTopWidth);
            const br = parsePx(cs.borderRightWidth);
            const bb = parsePx(cs.borderBottomWidth);
            const il = rawBox.left + bl;
            const it = rawBox.top + bt;
            const ir = Math.max(il, rawBox.right - br);
            const ib = Math.max(it, rawBox.bottom - bb);
            if (ir - il > minRectSize && ib - it > minRectSize) {
              boxRect = { left: il, top: it, right: ir, bottom: ib, width: ir - il, height: ib - it };
            }
          }

          const isFullViewport = Boolean(
            viewport &&
            rawBox.left <= viewport.left + 1 &&
            rawBox.top <= viewport.top + 1 &&
            rawBox.right >= viewport.right - 1 &&
            rawBox.bottom >= viewport.bottom - 1
          );

          if (clipped) {
            overlapRects = clipRectList(overlapRects, boxRect, clipX, clipY);
            if (!isFullViewport) {
              offscreenRects = clipRectList(offscreenRects, boxRect, clipX, clipY);
            }
          }

          if (!isFullViewport) {
            if (cur === ownerEl || clipped || !crossedOutOfFlow) {
              containers.push({
                id: getElementId(cur),
                selector: getSelector(cur),
                rect: boxRect,
                clipped,
              });
            }

            // Fallback for -webkit-line-clamp or text-only clipped elements whose scroll size overflows
            if (cur === ownerEl && clipped) {
              const hasLineClamp =
                (cs.webkitLineClamp && cs.webkitLineClamp !== 'none' && cs.webkitLineClamp !== '0') ||
                (cs.lineClamp && cs.lineClamp !== 'none' && cs.lineClamp !== '0');
              const hasBlockChildren = cur.children && cur.children.length > 0 && !hasLineClamp;
              if (!hasBlockChildren && cur.clientWidth > 0 && cur.clientHeight > 0) {
                boxes.push({
                  id: getElementId(cur),
                  selector: getSelector(cur),
                  rect: boxRect,
                  clipped: true,
                  text: textSnippet,
                  scrollWidth: clipX ? cur.scrollWidth : cur.clientWidth,
                  clientWidth: cur.clientWidth,
                  scrollHeight: clipY ? cur.scrollHeight : cur.clientHeight,
                  clientHeight: cur.clientHeight,
                });
              }
            }
          }
        }
      }

      prev = cur;
      cur = cur.parentElement;
    }

    texts.push({
      id: group.id,
      groupId: group.id,
      selector: group.selector,
      text: textSnippet,
      rects: group.rects,
      overlapRects,
      offscreenRects,
      containers,
    });
  });

  // Self-contained geometry evaluation (mirrors checkBoxes with zero external closures)
  function formatEdges(obj) {
    const parts = [];
    if (obj.left > 0) parts.push('left: ' + round2(obj.left) + 'px');
    if (obj.top > 0) parts.push('top: ' + round2(obj.top) + 'px');
    if (obj.right > 0) parts.push('right: ' + round2(obj.right) + 'px');
    if (obj.bottom > 0) parts.push('bottom: ' + round2(obj.bottom) + 'px');
    return parts.join(', ');
  }

  const issues = [];

  // 1. Overlaps
  for (let i = 0; i < texts.length; i++) {
    const a = texts[i];
    if (a.overlapRects.length === 0) continue;
    for (let j = i + 1; j < texts.length; j++) {
      const b = texts[j];
      if (b.overlapRects.length === 0) continue;
      if (a.id === b.id || a.groupId === b.groupId) continue;

      let best = null;
      for (let ri = 0; ri < a.overlapRects.length; ri++) {
        const ra = a.overlapRects[ri];
        for (let rj = 0; rj < b.overlapRects.length; rj++) {
          const rb = b.overlapRects[rj];
          const left = Math.max(ra.left, rb.left);
          const top = Math.max(ra.top, rb.top);
          const right = Math.min(ra.right, rb.right);
          const bottom = Math.min(ra.bottom, rb.bottom);
          const width = right - left;
          const height = bottom - top;
          if (width > overlapTol && height > overlapTol) {
            const area = width * height;
            if (area > minOverlapArea && (!best || area > best.area)) {
              best = { ra, rb, left, top, right, bottom, width, height, area };
            }
          }
        }
      }

      if (best) {
        issues.push({
          type: 'overlap',
          message: 'Text overlap between ' + a.selector + ' and ' + b.selector +
            ' (' + round2(best.width) + 'x' + round2(best.height) + 'px)',
          a: { id: a.id, selector: a.selector, text: a.text, rect: formatRect(best.ra) },
          b: { id: b.id, selector: b.selector, text: b.text, rect: formatRect(best.rb) },
          overlap: {
            left: round2(best.left),
            top: round2(best.top),
            right: round2(best.right),
            bottom: round2(best.bottom),
            width: round2(best.width),
            height: round2(best.height),
            area: round2(best.area),
          },
        });
      }
    }
  }

  // 2. Overflows
  const reportedBoxIds = new Set();
  for (let i = 0; i < texts.length; i++) {
    const item = texts[i];
    const reportedMax = { left: 0, top: 0, right: 0, bottom: 0 };

    for (let ci = 0; ci < item.containers.length; ci++) {
      const container = item.containers[ci];
      const boxRect = container.rect;
      let maxLeft = 0;
      let maxTop = 0;
      let maxRight = 0;
      let maxBottom = 0;
      let worstRect = null;
      let worstScore = 0;

      for (let ri = 0; ri < item.rects.length; ri++) {
        const r = item.rects[ri];
        const ovL = Math.max(0, boxRect.left - r.left);
        const ovT = Math.max(0, boxRect.top - r.top);
        const ovR = Math.max(0, r.right - boxRect.right);
        const ovB = Math.max(0, r.bottom - boxRect.bottom);
        if (ovL > maxLeft) maxLeft = ovL;
        if (ovT > maxTop) maxTop = ovT;
        if (ovR > maxRight) maxRight = ovR;
        if (ovB > maxBottom) maxBottom = ovB;
        const score = Math.max(ovL, ovT, ovR, ovB);
        if (score > worstScore) {
          worstScore = score;
          worstRect = r;
        }
      }

      const eLeft = maxLeft > overflowTol ? maxLeft : 0;
      const eTop = maxTop > overflowTol ? maxTop : 0;
      const eRight = maxRight > overflowTol ? maxRight : 0;
      const eBottom = maxBottom > overflowTol ? maxBottom : 0;
      const eMax = Math.max(eLeft, eTop, eRight, eBottom);

      if (eMax > 0 && worstRect) {
        const hasNewExcursion =
          (eLeft > 0 && eLeft > reportedMax.left + overflowTol) ||
          (eTop > 0 && eTop > reportedMax.top + overflowTol) ||
          (eRight > 0 && eRight > reportedMax.right + overflowTol) ||
          (eBottom > 0 && eBottom > reportedMax.bottom + overflowTol);

        if (!hasNewExcursion) continue;

        if (eLeft > reportedMax.left) reportedMax.left = eLeft;
        if (eTop > reportedMax.top) reportedMax.top = eTop;
        if (eRight > reportedMax.right) reportedMax.right = eRight;
        if (eBottom > reportedMax.bottom) reportedMax.bottom = eBottom;

        reportedBoxIds.add(container.id);
        const ovObj = {
          left: round2(eLeft),
          top: round2(eTop),
          right: round2(eRight),
          bottom: round2(eBottom),
          max: round2(eMax),
        };
        issues.push({
          type: 'overflow',
          message: 'Text overflows box ' + container.selector + ' (' + formatEdges(ovObj) + ')',
          box: {
            id: container.id,
            selector: container.selector,
            rect: formatRect(boxRect),
            clipped: Boolean(container.clipped),
          },
          target: {
            id: item.id,
            selector: item.selector,
            text: item.text,
            rect: formatRect(worstRect),
          },
          overflow: ovObj,
        });
      }
    }
  }

  for (let i = 0; i < boxes.length; i++) {
    const box = boxes[i];
    if (reportedBoxIds.has(box.id)) continue;
    const ovR = Math.max(0, box.scrollWidth - box.clientWidth);
    const ovB = Math.max(0, box.scrollHeight - box.clientHeight);
    const eRight = ovR > overflowTol ? ovR : 0;
    const eBottom = ovB > overflowTol ? ovB : 0;
    const eMax = Math.max(eRight, eBottom);
    if (eMax > 0) {
      reportedBoxIds.add(box.id);
      const ovObj = {
        left: 0,
        top: 0,
        right: round2(eRight),
        bottom: round2(eBottom),
        max: round2(eMax),
      };
      const formattedBox = formatRect(box.rect);
      issues.push({
        type: 'overflow',
        message: 'Text overflows box ' + box.selector + ' (' + formatEdges(ovObj) + ')',
        box: {
          id: box.id,
          selector: box.selector,
          rect: formattedBox,
          clipped: Boolean(box.clipped),
        },
        target: {
          id: box.id,
          selector: box.selector,
          text: box.text,
          rect: formattedBox,
        },
        overflow: ovObj,
      });
    }
  }

  // 3. Offscreen
  if (viewport) {
    const vpFormatted = formatRect(viewport);
    for (let i = 0; i < texts.length; i++) {
      const item = texts[i];
      if (item.offscreenRects.length === 0) continue;

      let maxLeft = 0;
      let maxTop = 0;
      let maxRight = 0;
      let maxBottom = 0;
      let worstRect = null;
      let worstScore = 0;

      for (let ri = 0; ri < item.offscreenRects.length; ri++) {
        const r = item.offscreenRects[ri];
        const offL = Math.max(0, viewport.left - r.left);
        const offT = Math.max(0, viewport.top - r.top);
        const offR = Math.max(0, r.right - viewport.right);
        const offB = Math.max(0, r.bottom - viewport.bottom);
        if (offL > maxLeft) maxLeft = offL;
        if (offT > maxTop) maxTop = offT;
        if (offR > maxRight) maxRight = offR;
        if (offB > maxBottom) maxBottom = offB;
        const score = Math.max(offL, offT, offR, offB);
        if (score > worstScore) {
          worstScore = score;
          worstRect = r;
        }
      }

      const eLeft = maxLeft > offscreenTol ? maxLeft : 0;
      const eTop = maxTop > offscreenTol ? maxTop : 0;
      const eRight = maxRight > offscreenTol ? maxRight : 0;
      const eBottom = maxBottom > offscreenTol ? maxBottom : 0;
      const eMax = Math.max(eLeft, eTop, eRight, eBottom);

      if (eMax > 0 && worstRect) {
        const offObj = {
          left: round2(eLeft),
          top: round2(eTop),
          right: round2(eRight),
          bottom: round2(eBottom),
          max: round2(eMax),
        };
        issues.push({
          type: 'offscreen',
          message: 'Text extends offscreen on ' + item.selector + ' (' + formatEdges(offObj) + ')',
          target: {
            id: item.id,
            selector: item.selector,
            text: item.text,
            rect: formatRect(worstRect),
          },
          viewport: vpFormatted,
          offscreen: offObj,
        });
      }
    }
  }

  return issues;
}

function checkCanvasTexts(entries, viewport, options) {
  const opts = options && typeof options === 'object' ? options : {};
  const list = Array.isArray(entries) ? entries : [];
  const dupTol = typeof opts.duplicateTolerance === 'number' ? opts.duplicateTolerance : 3;
  const deduped = [];

  for (let i = 0; i < list.length; i++) {
    const entry = list[i];
    if (!entry || typeof entry !== 'object') continue;
    const text = typeof entry.text === 'string' ? entry.text.trim() : '';
    if (!text) continue;
    const alpha = typeof entry.alpha === 'number' ? entry.alpha : 1;
    if (alpha <= 0.05) continue;
    const r = entry.rect;
    if (!r || typeof r !== 'object') continue;
    const width = r.right - r.left;
    const height = r.bottom - r.top;
    if (!(Number.isFinite(width) && Number.isFinite(height) && width > 0.5 && height > 0.5)) continue;

    // Deduplicate strokeText + fillText or repeated draws of identical text at the same spot
    let isDup = false;
    for (let j = 0; j < deduped.length; j++) {
      const prev = deduped[j];
      if (
        prev.text === text &&
        Math.abs(prev.rect.left - r.left) <= dupTol &&
        Math.abs(prev.rect.top - r.top) <= dupTol &&
        Math.abs(prev.rect.right - r.right) <= dupTol &&
        Math.abs(prev.rect.bottom - r.bottom) <= dupTol
      ) {
        isDup = true;
        break;
      }
    }
    if (!isDup) {
      deduped.push({
        id: entry.id || ('canvas-' + deduped.length),
        selector: 'canvas-text("' + (text.length > 24 ? text.slice(0, 23) + '…' : text) + '")',
        text,
        rect: { left: r.left, top: r.top, right: r.right, bottom: r.bottom },
      });
    }
  }

  return checkBoxes(
    { viewport, texts: deduped, boxes: [] },
    {
      overlapTolerance: typeof opts.overlapTolerance === 'number' ? opts.overlapTolerance : 2,
      offscreenTolerance: typeof opts.offscreenTolerance === 'number' ? opts.offscreenTolerance : 2,
      minOverlapArea: typeof opts.minOverlapArea === 'number' ? opts.minOverlapArea : 24,
    }
  );
}

module.exports = { inspectLayout, checkBoxes, checkCanvasTexts };
