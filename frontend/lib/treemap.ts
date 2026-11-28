/** Squarified treemap layout (Bruls, Huizing, van Wijk). */

export interface TreemapItem {
  id: string;
  value: number;
}

export interface TreemapRect {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
}

interface Box {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** Worst aspect ratio of a row of areas laid along a side of length `side`. */
function worstRatio(areas: number[], side: number): number {
  const sum = areas.reduce((a, b) => a + b, 0);
  const thickness = sum / side;
  return Math.max(...areas.map((a) => Math.max(a / thickness / thickness, thickness * thickness / a)));
}

/** Place a row along the shorter side of the box; return rects and the box left over. */
function layoutRow(row: { id: string; area: number }[], box: Box): [TreemapRect[], Box] {
  const sum = row.reduce((a, r) => a + r.area, 0);
  const horizontal = box.width >= box.height;
  const thickness = sum / (horizontal ? box.height : box.width);
  let offset = 0;
  const rects = row.map((r) => {
    const length = r.area / thickness;
    const rect = horizontal
      ? { id: r.id, x: box.x, y: box.y + offset, width: thickness, height: length }
      : { id: r.id, x: box.x + offset, y: box.y, width: length, height: thickness };
    offset += length;
    return rect;
  });
  const rest = horizontal
    ? { ...box, x: box.x + thickness, width: box.width - thickness }
    : { ...box, y: box.y + thickness, height: box.height - thickness };
  return [rects, rest];
}

/**
 * Lay items out in a width x height area, each rect's area proportional to
 * its value. Non-positive values are dropped.
 */
export function treemap(items: TreemapItem[], width: number, height: number): TreemapRect[] {
  const positive = items.filter((i) => i.value > 0).sort((a, b) => b.value - a.value);
  const total = positive.reduce((sum, i) => sum + i.value, 0);
  const queue = positive.map((i) => ({ id: i.id, area: (i.value / total) * width * height }));
  const result: TreemapRect[] = [];
  let box: Box = { x: 0, y: 0, width, height };
  let row: typeof queue = [];
  while (queue.length) {
    const side = Math.min(box.width, box.height);
    const next = queue[0];
    const areas = row.map((r) => r.area);
    if (!row.length || worstRatio([...areas, next.area], side) <= worstRatio(areas, side)) {
      row.push(queue.shift()!);
      continue;
    }
    const [rects, rest] = layoutRow(row, box);
    result.push(...rects);
    box = rest;
    row = [];
  }
  if (row.length) result.push(...layoutRow(row, box)[0]);
  return result;
}
