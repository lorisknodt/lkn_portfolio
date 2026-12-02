# Device frames

- `static/media/phone-frame.webp`: the generic phone of ripida.com (rendered from its 3D model,
  `site/phone3d.js` in the Ripida repo, `frameOverlay`). `phone-frame-feastly.webp`: same image,
  cyan rim light recolored to Feastly's orange.
- `static/media/tablet-frame.webp`: a tablet of the same family for CLM, rendered from
  `tablet3d.js` (three.js 0.160). To regenerate: serve a page that maps `three` and
  `three/addons/` with an import map, imports `frameOverlay()` from this file, and save the
  returned PNG (`url`) as WebP. The returned `left/top/width/height` (in % of the screen) and
  `radius` go in the `.proj--tablet` rules of `static/css/style.css`.
