'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

async function loadReflow() {
  const url = pathToFileURL(path.join(__dirname, 'core', 'runtime', 'reflow.js')).href;
  return import(url);
}

test('computeReflowLayout produces stacked portrait and split landscape layouts without overlap', async () => {
  const { computeReflowLayout } = await loadReflow();
  const p = computeReflowLayout(360, 640, '9:16');
  const l = computeReflowLayout(640, 360, '16:9');

  assert.equal(p.orientation, 'portrait');
  assert.equal(p.arrangement, 'stack');
  assert.equal(l.orientation, 'landscape');
  assert.equal(l.arrangement, 'split');

  // Portrait stacks hero above detail
  assert.ok(p.heroBox.y + p.heroBox.h <= p.detailBox.y, 'portrait hero must sit above detail');
  assert.ok(p.detailBox.y + p.detailBox.h <= p.captionBox.y, 'portrait detail must sit above caption');
  assert.ok(p.titleBox.y + p.titleBox.h <= p.heroBox.y, 'portrait title must sit above hero');

  // Landscape splits hero left, detail right
  assert.ok(l.heroBox.x + l.heroBox.w <= l.detailBox.x, 'landscape hero must sit left of detail');
  assert.ok(l.titleBox.y + l.titleBox.h <= l.heroBox.y, 'landscape title must sit above hero');
  assert.ok(l.heroBox.y + l.heroBox.h <= l.captionBox.y, 'landscape hero must sit above caption');

  // Both respect safe margins
  for (const cfg of [p, l]) {
    for (const box of [cfg.titleBox, cfg.heroBox, cfg.detailBox, cfg.captionBox]) {
      assert.ok(box.x >= cfg.safe.left - 1);
      assert.ok(box.y >= cfg.safe.top - 1);
      assert.ok(box.x + box.w <= cfg.safe.right + 1);
      assert.ok(box.y + box.h <= cfg.safe.bottom + 1);
    }
  }
});

test('fitContain preserves uniform aspect ratio (no stretching)', async () => {
  const { fitContain } = await loadReflow();
  const wide = fitContain(800, 400, { x: 10, y: 20, w: 300, h: 300 });
  assert.equal(wide.scaleX, wide.scaleY);
  assert.ok(Math.abs(wide.w / wide.h - 2.0) < 1e-6);
  assert.ok(wide.w <= 300 && wide.h <= 300);

  const tall = fitContain(200, 600, { x: 0, y: 0, w: 400, h: 300 });
  assert.equal(tall.scaleX, tall.scaleY);
  assert.ok(Math.abs(tall.h / tall.w - 3.0) < 1e-6);
  assert.ok(tall.w <= 400 && tall.h <= 300);

  assert.throws(() => fitContain(0, 100, { x: 0, y: 0, w: 100, h: 100 }));
});

test('resolveAspectDimensions swaps orientation cleanly with even pixel sizes', async () => {
  const { resolveAspectDimensions } = await loadReflow();
  assert.deepEqual(resolveAspectDimensions('16:9', 360, 640), { width: 640, height: 360 });
  assert.deepEqual(resolveAspectDimensions('9:16', 640, 360), { width: 360, height: 640 });
  assert.deepEqual(resolveAspectDimensions('16:9'), { width: 1920, height: 1080 });
  assert.deepEqual(resolveAspectDimensions('9:16'), { width: 1080, height: 1920 });
});

test('layoutGrid keeps all cells inside container without overlap', async () => {
  const { layoutGrid } = await loadReflow();
  const box = { x: 20, y: 40, w: 300, h: 180 };
  const cells = layoutGrid(4, box, { gap: 10 });
  assert.equal(cells.length, 4);
  for (const c of cells) {
    assert.ok(c.x >= box.x && c.y >= box.y);
    assert.ok(c.x + c.w <= box.x + box.w + 0.01);
    assert.ok(c.y + c.h <= box.y + box.h + 0.01);
  }
});
