'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { inspectLayout, checkBoxes, checkCanvasTexts } = require('./layout.cjs');

// ---------------------------------------------------------------------------
// Minimal DOM harness for running serialized inspectLayout() in pure Node
// ---------------------------------------------------------------------------
function createMockEnv(viewportWidth, viewportHeight, rootSpec) {
  const defaultStyle = {
    display: 'block',
    visibility: 'visible',
    opacity: '1',
    position: 'static',
    transform: 'none',
    filter: 'none',
    perspective: 'none',
    willChange: 'auto',
    overflow: 'visible',
    overflowX: 'visible',
    overflowY: 'visible',
    fontSize: '16px',
    marginLeft: '0px',
    marginRight: '0px',
    marginTop: '0px',
    marginBottom: '0px',
    borderLeftWidth: '0px',
    borderTopWidth: '0px',
    borderRightWidth: '0px',
    borderBottomWidth: '0px',
    clip: 'auto',
    clipPath: 'none',
    contentVisibility: 'visible',
    webkitLineClamp: 'none',
    lineClamp: 'none',
  };

  function makeElement(spec, parent) {
    const attrs = Object.assign({}, spec.attrs || {});
    const style = Object.assign({}, defaultStyle, spec.style || {});
    if (spec.style && spec.style.overflow && !spec.style.overflowX) style.overflowX = spec.style.overflow;
    if (spec.style && spec.style.overflow && !spec.style.overflowY) style.overflowY = spec.style.overflow;

    const box = spec.rect || { left: 0, top: 0, right: viewportWidth, bottom: viewportHeight };
    const width = box.width !== undefined ? box.width : (box.right - box.left);
    const height = box.height !== undefined ? box.height : (box.bottom - box.top);

    const el = {
      nodeType: 1,
      tagName: (spec.tag || 'DIV').toUpperCase(),
      namespaceURI: spec.ns || 'http://www.w3.org/1999/xhtml',
      id: spec.id || '',
      className: spec.className || '',
      hidden: Boolean(spec.hidden),
      parentElement: parent || null,
      children: [],
      childNodes: [],
      clientWidth: spec.clientWidth !== undefined ? spec.clientWidth : width,
      clientHeight: spec.clientHeight !== undefined ? spec.clientHeight : height,
      scrollWidth: spec.scrollWidth !== undefined ? spec.scrollWidth : width,
      scrollHeight: spec.scrollHeight !== undefined ? spec.scrollHeight : height,
      _style: style,
      _attrs: attrs,
      hasAttribute(name) {
        return Object.prototype.hasOwnProperty.call(this._attrs, name);
      },
      getAttribute(name) {
        return this.hasAttribute(name) ? String(this._attrs[name]) : null;
      },
      getBoundingClientRect() {
        return {
          left: box.left,
          top: box.top,
          right: box.left + width,
          bottom: box.top + height,
          width,
          height,
        };
      },
    };

    const rawChildren = spec.children || [];
    for (let i = 0; i < rawChildren.length; i++) {
      const childSpec = rawChildren[i];
      if (childSpec.text !== undefined) {
        const textNode = {
          nodeType: 3,
          nodeValue: childSpec.text,
          parentElement: el,
          _rects: childSpec.rects || [],
        };
        el.childNodes.push(textNode);
      } else {
        const childEl = makeElement(childSpec, el);
        el.children.push(childEl);
        el.childNodes.push(childEl);
      }
    }
    return el;
  }

  const htmlEl = makeElement({
    tag: 'HTML',
    rect: { left: 0, top: 0, width: viewportWidth, height: viewportHeight },
    children: [rootSpec],
  }, null);
  const bodyEl = htmlEl.children[0];

  function collectTextNodes(node, acc) {
    if (node.nodeType === 3) {
      acc.push(node);
      return;
    }
    const kids = node.childNodes || [];
    for (let i = 0; i < kids.length; i++) {
      collectTextNodes(kids[i], acc);
    }
  }

  const documentMock = {
    documentElement: htmlEl,
    body: bodyEl,
    createTreeWalker(root) {
      const nodes = [];
      collectTextNodes(root, nodes);
      let idx = 0;
      return {
        nextNode() {
          return idx < nodes.length ? nodes[idx++] : null;
        },
      };
    },
    createRange() {
      let targetNode = null;
      return {
        setStart(node) { targetNode = node; },
        setEnd() {},
        selectNodeContents(node) { targetNode = node; },
        getClientRects() {
          return targetNode ? targetNode._rects : [];
        },
      };
    },
  };

  const windowMock = {
    innerWidth: viewportWidth,
    innerHeight: viewportHeight,
    getComputedStyle(el) {
      return el._style || defaultStyle;
    },
  };

  const nodeFilterMock = { SHOW_TEXT: 4 };

  return { windowMock, documentMock, nodeFilterMock };
}

function runSerializedInspectLayout(env, options) {
  // Execute inspectLayout from its source string in an isolated function scope
  // with NO access to layout.cjs module variables or closures.
  const runner = new Function(
    'window',
    'document',
    'getComputedStyle',
    'NodeFilter',
    'options',
    'return (' + inspectLayout.toString() + ')(options);'
  );
  return runner(
    env.windowMock,
    env.documentMock,
    env.windowMock.getComputedStyle,
    env.nodeFilterMock,
    options
  );
}

// ---------------------------------------------------------------------------
// Exports
// ---------------------------------------------------------------------------
test('exports inspectLayout and checkBoxes functions', () => {
  assert.equal(typeof inspectLayout, 'function');
  assert.equal(typeof checkBoxes, 'function');
});

// ---------------------------------------------------------------------------
// checkBoxes: Overlaps
// ---------------------------------------------------------------------------
test('checkBoxes detects overlapping visible text and ignores touching/subpixel edges', () => {
  const issues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [
      {
        id: 'title',
        selector: 'h1.title',
        text: 'Hello',
        rects: [{ left: 100, top: 100, right: 400, bottom: 160 }],
      },
      {
        id: 'subtitle',
        selector: 'p.sub',
        text: 'World',
        rects: [{ left: 200, top: 140, right: 500, bottom: 180 }],
      },
      {
        id: 'adjacent',
        selector: 'p.adj',
        text: 'Touching',
        rects: [{ left: 100, top: 180, right: 300, bottom: 210 }],
      },
      {
        id: 'subpixel',
        selector: 'p.subpx',
        text: 'Subpixel',
        rects: [{ left: 100, top: 208.5, right: 300, bottom: 240 }],
      },
    ],
  });

  assert.equal(issues.length, 1);
  assert.equal(issues[0].type, 'overlap');
  assert.equal(issues[0].a.id, 'title');
  assert.equal(issues[0].b.id, 'subtitle');
  assert.equal(issues[0].overlap.width, 200);
  assert.equal(issues[0].overlap.height, 20);
  assert.equal(issues[0].overlap.area, 4000);
});

test('checkBoxes handles multiline text without L-shape false positives and deduplicates multi-line hits', () => {
  // Multiline paragraph: wide line 1, short line 2; badge sits cleanly next to line 2
  const cleanIssues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [
      {
        id: 'para',
        rects: [
          { left: 100, top: 100, right: 500, bottom: 130 },
          { left: 100, top: 134, right: 220, bottom: 164 },
        ],
      },
      {
        id: 'badge',
        rects: [{ left: 260, top: 134, right: 420, bottom: 164 }],
      },
    ],
  });
  assert.deepEqual(cleanIssues, []);

  // Same multiline paragraph, but badge collides with both line 1 and line 2 -> single issue
  const hitIssues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [
      {
        id: 'para',
        rects: [
          { left: 100, top: 100, right: 500, bottom: 130 },
          { left: 100, top: 134, right: 220, bottom: 164 },
        ],
      },
      {
        id: 'badge',
        rects: [{ left: 150, top: 110, right: 300, bottom: 160 }],
      },
    ],
  });
  assert.equal(hitIssues.length, 1);
  assert.equal(hitIssues[0].type, 'overlap');
  assert.equal(hitIssues[0].overlap.width, 150);
  assert.equal(hitIssues[0].overlap.height, 20);
});

test('checkBoxes ignores hidden, ignored, same groupId, and clipped-away overlapRects', () => {
  const issues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [
      { id: 'a', groupId: 'g1', rects: [{ x: 10, y: 10, width: 200, height: 30 }] },
      { id: 'b', groupId: 'g1', rects: [{ x: 20, y: 15, width: 200, height: 30 }] },
      { id: 'c', hidden: true, rects: [{ x: 20, y: 15, width: 200, height: 30 }] },
      { id: 'd', ignore: true, rects: [{ x: 20, y: 15, width: 200, height: 30 }] },
      {
        id: 'clippedOut',
        rects: [{ x: 20, y: 15, width: 200, height: 30 }],
        overlapRects: [],
      },
    ],
  });
  assert.deepEqual(issues, []);
});

// ---------------------------------------------------------------------------
// checkBoxes: Overflowing boxes
// ---------------------------------------------------------------------------
test('checkBoxes detects horizontal and vertical box overflow and deduplicates identical outer wrappers', () => {
  const issues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [
      {
        id: 'card-text',
        selector: '.card > p',
        text: 'Too long text',
        rects: [
          { left: 100, top: 100, right: 360, bottom: 130 },
          { left: 100, top: 135, right: 250, bottom: 210 },
        ],
        containers: [
          { id: 'card', selector: '.card', rect: { left: 100, top: 100, right: 300, bottom: 180 }, clipped: true },
          // Outer wrapper with same bounds should be deduplicated
          { id: 'wrapper', selector: '.wrapper', rect: { left: 100, top: 100, right: 300, bottom: 180 }, clipped: false },
          // Tighter outer clip on left/right should still be caught
          { id: 'tight-outer', selector: '.outer', rect: { left: 100, top: 100, right: 260, bottom: 180 }, clipped: true },
        ],
      },
    ],
  });

  assert.equal(issues.length, 2);
  assert.equal(issues[0].type, 'overflow');
  assert.equal(issues[0].box.id, 'card');
  assert.equal(issues[0].overflow.right, 60);
  assert.equal(issues[0].overflow.bottom, 30);

  assert.equal(issues[1].type, 'overflow');
  assert.equal(issues[1].box.id, 'tight-outer');
  assert.equal(issues[1].overflow.right, 100);
});

test('checkBoxes detects standalone scroll overflow without duplicating already-reported boxes', () => {
  const issues = checkBoxes({
    viewport: { width: 1920, height: 1080 },
    texts: [],
    boxes: [
      {
        id: 'clamped',
        selector: 'p.clamp',
        rect: { left: 50, top: 50, width: 300, height: 60 },
        clipped: true,
        clientWidth: 300,
        scrollWidth: 300,
        clientHeight: 60,
        scrollHeight: 112,
        text: 'Clamped lines',
      },
      {
        id: 'ok-box',
        rect: { left: 50, top: 200, width: 300, height: 60 },
        clientWidth: 300,
        scrollWidth: 301,
        clientHeight: 60,
        scrollHeight: 61.5,
      },
    ],
  });

  assert.equal(issues.length, 1);
  assert.equal(issues[0].type, 'overflow');
  assert.equal(issues[0].box.id, 'clamped');
  assert.equal(issues[0].overflow.bottom, 52);
});

// ---------------------------------------------------------------------------
// checkBoxes: Offscreen text
// ---------------------------------------------------------------------------
test('checkBoxes detects offscreen text on all four viewport edges and respects tolerance', () => {
  const issues = checkBoxes({
    viewport: { width: 1280, height: 720 },
    texts: [
      { id: 'left-off', rects: [{ left: -25, top: 100, right: 100, bottom: 130 }] },
      { id: 'right-off', rects: [{ left: 1200, top: 100, right: 1340, bottom: 130 }] },
      { id: 'top-off', rects: [{ left: 100, top: -12, right: 300, bottom: 20 }] },
      { id: 'bottom-off', rects: [{ left: 100, top: 700, right: 300, bottom: 750 }] },
      {
        id: 'barely-in',
        rects: [
          { left: -1.5, top: 300, right: 1281.5, bottom: 340 },
          { left: 500, top: -1.5, right: 700, bottom: 280 },
          { left: 500, top: 360, right: 700, bottom: 721 },
        ],
      },
    ],
  });

  assert.equal(issues.length, 4);
  assert.deepEqual(
    issues.map((i) => ({ id: i.target.id, type: i.type, off: i.offscreen })),
    [
      { id: 'left-off', type: 'offscreen', off: { left: 25, top: 0, right: 0, bottom: 0, max: 25 } },
      { id: 'right-off', type: 'offscreen', off: { left: 0, top: 0, right: 60, bottom: 0, max: 60 } },
      { id: 'top-off', type: 'offscreen', off: { left: 0, top: 12, right: 0, bottom: 0, max: 12 } },
      { id: 'bottom-off', type: 'offscreen', off: { left: 0, top: 0, right: 0, bottom: 30, max: 30 } },
    ]
  );
});

// ---------------------------------------------------------------------------
// inspectLayout: Standalone serialization & DOM edge cases
// ---------------------------------------------------------------------------
test('inspectLayout is standalone serializable and detects overlap, overflow, and offscreen in DOM', () => {
  const env = createMockEnv(1920, 1080, {
    tag: 'BODY',
    style: { overflow: 'hidden' },
    children: [
      {
        tag: 'DIV',
        id: 'stage',
        style: { overflow: 'hidden' },
        rect: { left: 0, top: 0, width: 1920, height: 1080 },
        children: [
          // 1. Overlapping pair
          {
            tag: 'H1',
            className: 'headline',
            rect: { left: 100, top: 100, width: 400, height: 60 },
            children: [{ text: 'Main Title', rects: [{ left: 100, top: 100, width: 320, height: 50 }] }],
          },
          {
            tag: 'P',
            className: 'sub',
            rect: { left: 120, top: 130, width: 400, height: 40 },
            children: [{ text: 'Colliding Subtitle', rects: [{ left: 120, top: 130, width: 260, height: 30 }] }],
          },
          // 2. Overflowing clipped card
          {
            tag: 'DIV',
            className: 'card',
            style: { overflow: 'hidden' },
            rect: { left: 100, top: 300, width: 200, height: 80 },
            children: [
              {
                tag: 'P',
                rect: { left: 100, top: 300, width: 200, height: 80 },
                scrollWidth: 340,
                children: [{ text: 'Very long clipped card title', rects: [{ left: 100, top: 310, width: 340, height: 24 }] }],
              },
            ],
          },
          // 3. Text sitting outside card that would overlap unclipped text, but card clipped it -> NO overlap!
          {
            tag: 'DIV',
            className: 'neighbor',
            rect: { left: 320, top: 300, width: 200, height: 80 },
            children: [{ text: 'Safe neighbor', rects: [{ left: 320, top: 310, width: 140, height: 24 }] }],
          },
          // 4. Offscreen text inside full-viewport stage with overflow:hidden -> still reported as offscreen!
          {
            tag: 'DIV',
            className: 'offscreen-label',
            rect: { left: 1850, top: 500, width: 200, height: 40 },
            children: [{ text: 'Clipped off right', rects: [{ left: 1850, top: 500, width: 180, height: 32 }] }],
          },
        ],
      },
    ],
  });

  const issues = runSerializedInspectLayout(env);
  // Must be pure JSON-serializable array
  assert.deepEqual(JSON.parse(JSON.stringify(issues)), issues);

  const types = issues.map((i) => i.type).sort();
  assert.deepEqual(types, ['offscreen', 'overflow', 'overlap']);

  const overlap = issues.find((i) => i.type === 'overlap');
  assert.equal(overlap.a.text, 'Main Title');
  assert.equal(overlap.b.text, 'Colliding Subtitle');

  const overflow = issues.find((i) => i.type === 'overflow');
  assert.equal(overflow.overflow.right, 140);

  const offscreen = issues.find((i) => i.type === 'offscreen');
  assert.equal(offscreen.offscreen.right, 110);
});

test('inspectLayout ignores hidden elements, [data-tv-ignore], inline siblings, font leading, and positioned badges', () => {
  const env = createMockEnv(1920, 1080, {
    tag: 'BODY',
    children: [
      // Visible text
      {
        tag: 'H1',
        className: 'hero',
        rect: { left: 100, top: 0, width: 500, height: 64 },
        clientHeight: 64,
        scrollHeight: 64,
        children: [
          // Slight font-leading overhang (-4px above top, +4px below bottom) with no scroll overflow
          { text: 'Hero ', rects: [{ left: 100, top: -4, width: 150, height: 72 }] },
          // Inline sibling in same block owner
          {
            tag: 'SPAN',
            style: { display: 'inline' },
            rect: { left: 248, top: -4, width: 150, height: 72 },
            children: [{ text: 'Title', rects: [{ left: 248, top: -4, width: 150, height: 72 }] }],
          },
        ],
      },
      // Stacked paragraph directly below hero at y=64 -> must NOT falsely overlap hero's font leading
      {
        tag: 'P',
        className: 'lead',
        rect: { left: 100, top: 64, width: 500, height: 32 },
        children: [{ text: 'Clean subtitle', rects: [{ left: 100, top: 64, width: 200, height: 28 }] }],
      },
      // Ignored via [data-tv-ignore] (nested descendant should also be ignored!)
      {
        tag: 'DIV',
        attrs: { 'data-tv-ignore': '' },
        rect: { left: 100, top: 0, width: 500, height: 100 },
        children: [
          {
            tag: 'P',
            rect: { left: 100, top: 10, width: 500, height: 80 },
            children: [{ text: 'Watermark', rects: [{ left: 100, top: 10, width: 400, height: 80 }] }],
          },
        ],
      },
      // Hidden via display:none, opacity:0, visibility:hidden, hidden attr, sr-only
      {
        tag: 'DIV',
        style: { display: 'none' },
        rect: { left: 100, top: 10, width: 400, height: 80 },
        children: [{ text: 'Display none', rects: [{ left: 100, top: 10, width: 400, height: 80 }] }],
      },
      {
        tag: 'DIV',
        style: { opacity: '0' },
        rect: { left: 100, top: 10, width: 400, height: 80 },
        children: [{ text: 'Opacity zero', rects: [{ left: 100, top: 10, width: 400, height: 80 }] }],
      },
      {
        tag: 'DIV',
        style: { visibility: 'hidden' },
        rect: { left: 100, top: 10, width: 400, height: 80 },
        children: [{ text: 'Visibility hidden', rects: [{ left: 100, top: 10, width: 400, height: 80 }] }],
      },
      {
        tag: 'DIV',
        hidden: true,
        rect: { left: 100, top: 10, width: 400, height: 80 },
        children: [{ text: 'HTML hidden', rects: [{ left: 100, top: 10, width: 400, height: 80 }] }],
      },
      {
        tag: 'SPAN',
        style: { position: 'absolute', overflow: 'hidden', clip: 'rect(0px, 0px, 0px, 0px)' },
        rect: { left: 100, top: 10, width: 1, height: 1 },
        children: [{ text: 'Screen reader only', rects: [{ left: 100, top: 10, width: 200, height: 20 }] }],
      },
      // Card with overflow:visible and an intentionally positioned corner badge sticking outside
      {
        tag: 'DIV',
        className: 'open-card',
        style: { position: 'relative', overflow: 'visible' },
        rect: { left: 700, top: 200, width: 300, height: 150 },
        children: [
          {
            tag: 'SPAN',
            className: 'corner-badge',
            style: { position: 'absolute', display: 'block' },
            rect: { left: 960, top: 180, width: 60, height: 24 },
            children: [{ text: 'NEW', rects: [{ left: 964, top: 182, width: 52, height: 20 }] }],
          },
          {
            tag: 'P',
            rect: { left: 720, top: 230, width: 260, height: 60 },
            children: [{ text: 'Card body', rects: [{ left: 720, top: 230, width: 120, height: 24 }] }],
          },
        ],
      },
    ],
  });

  const issues = runSerializedInspectLayout(env);
  assert.deepEqual(issues, []);
});

test('inspectLayout catches visibility:visible child inside visibility:hidden parent and line-clamp overflow', () => {
  const env = createMockEnv(1280, 720, {
    tag: 'BODY',
    children: [
      {
        tag: 'DIV',
        style: { visibility: 'hidden' },
        rect: { left: 0, top: 0, width: 1280, height: 720 },
        children: [
          {
            tag: 'P',
            className: 'visible-override',
            style: { visibility: 'visible' },
            rect: { left: 1200, top: 100, width: 200, height: 30 },
            children: [{ text: 'Still visible offscreen', rects: [{ left: 1200, top: 100, width: 160, height: 24 }] }],
          },
        ],
      },
      {
        tag: 'P',
        className: 'clamped',
        style: { overflow: 'hidden', webkitLineClamp: '2' },
        rect: { left: 100, top: 200, width: 300, height: 48 },
        clientHeight: 48,
        scrollHeight: 96,
        children: [
          // Even if browser collapses clamped Range rects inside 48px, scrollHeight catches it
          { text: 'Line 1 Line 2 Line 3 Line 4', rects: [{ left: 100, top: 200, width: 280, height: 22 }, { left: 100, top: 224, width: 260, height: 22 }] },
        ],
      },
    ],
  });

  const issues = runSerializedInspectLayout(env);
  assert.equal(issues.length, 2);
  const off = issues.find((i) => i.type === 'offscreen');
  const ov = issues.find((i) => i.type === 'overflow');
  assert.ok(off);
  assert.equal(off.offscreen.right, 80);
  assert.ok(ov);
  assert.equal(ov.overflow.bottom, 48);
});

// ---------------------------------------------------------------------------
// checkCanvasTexts: Canvas draw-call text overlap, offscreen & false-positive guards
// ---------------------------------------------------------------------------
test('checkCanvasTexts detects overlapping and offscreen canvas text', () => {
  const issues = checkCanvasTexts(
    [
      { id: 't1', text: 'Tiêu đề chính', alpha: 1, rect: { left: 100, top: 100, right: 360, bottom: 148 } },
      { id: 't2', text: 'Phụ đề đè lên', alpha: 1, rect: { left: 180, top: 120, right: 420, bottom: 164 } },
      { id: 't3', text: 'Tràn biên phải', alpha: 1, rect: { left: 590, top: 300, right: 760, bottom: 340 } },
    ],
    { width: 720, height: 1280 }
  );
  const types = issues.map((i) => i.type).sort();
  assert.deepEqual(types, ['offscreen', 'overlap']);
});

test('checkCanvasTexts deduplicates strokeText+fillText and ignores invisible or blank text', () => {
  const issues = checkCanvasTexts(
    [
      { id: 'a1', method: 'strokeText', text: 'Xin chào', alpha: 1, rect: { left: 80, top: 100, right: 260, bottom: 140 } },
      { id: 'a2', method: 'fillText', text: 'Xin chào', alpha: 1, rect: { left: 81, top: 101, right: 261, bottom: 141 } },
      { id: 'b1', method: 'fillText', text: '   ', alpha: 1, rect: { left: 80, top: 100, right: 260, bottom: 140 } },
      { id: 'c1', method: 'fillText', text: 'Mờ ẩn', alpha: 0.03, rect: { left: 80, top: 100, right: 900, bottom: 140 } },
      { id: 'd1', method: 'fillText', text: 'Nhãn riêng', alpha: 1, rect: { left: 80, top: 200, right: 240, bottom: 236 } },
    ],
    { width: 720, height: 1280 }
  );
  assert.deepEqual(issues, []);
});
