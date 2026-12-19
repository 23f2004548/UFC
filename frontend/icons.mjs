// Rasterize the three geometric paths of our app mark without native dependencies.
import { deflateSync, crc32 } from "node:zlib";
import { writeFileSync } from "node:fs";
const bytes = (n) => {
  const b = Buffer.alloc(4);
  b.writeUInt32BE(n);
  return b;
};
function chunk(type, body) {
  const content = Buffer.concat([Buffer.from(type), body]);
  return Buffer.concat([bytes(body.length), content, bytes(crc32(content))]);
}
const letter = [
  [194, 146],
  [319, 146],
  [352, 184],
  [332, 256],
  [282, 275],
  [323, 366],
  [255, 366],
  [216, 266],
  [190, 366],
  [132, 366],
];
const hole = [
  [238, 199],
  [228, 235],
  [274, 235],
  [286, 199],
];
function inside(points, x, y) {
  let result = false;
  for (const [i, [a, b]] of points.entries()) {
    const [c, d] = points[(i + 1) % points.length];
    if (b > y !== d > y && x < ((c - a) * (y - b)) / (d - b) + a)
      result = !result;
  }
  return result;
}
for (const n of [192, 512]) {
  const rows = Buffer.alloc(n * (3 * n + 1));
  for (let j = 0; j < n; j++)
    for (let i = 0; i < n; i++) {
      const x = (i * 512) / n,
        y = (j * 512) / n,
        a = Math.abs(x - 256),
        b = Math.abs(y - 256);
      const oct = Math.max(Math.max(a, b) - 196, (a + b - 276) / Math.SQRT2);
      const rgb =
        inside(letter, x, y) && !inside(hole, x, y)
          ? [255, 255, 255]
          : Math.abs(oct) < 11
            ? [255, 87, 53]
            : [20, 25, 31];
      rows.set(rgb, j * (3 * n + 1) + 1 + i * 3);
    }
  const header = Buffer.concat([
    bytes(n),
    bytes(n),
    Buffer.from([8, 2, 0, 0, 0]),
  ]);
  writeFileSync(
    "public/icon-" + n + ".png",
    Buffer.concat([
      Buffer.from("89504e470d0a1a0a", "hex"),
      chunk("IHDR", header),
      chunk("IDAT", deflateSync(rows)),
      chunk("IEND", Buffer.alloc(0)),
    ]),
  );
}
