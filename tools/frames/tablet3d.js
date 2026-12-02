// Tablette générique, de la même famille que le téléphone de ripida.com (site/phone3d.js) :
// tranche plate en métal, bords noirs, coins arrondis, petite caméra centrée dans le bord du haut,
// aucune marque. Rendue une fois vue de face, écran transparent (frameOverlay), pour CLM.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// millimètres ; l'écran a le rapport des enregistrements CLM (800 × 1200)
const SW = 150, SH = 225, SR = 7.5;       // écran visible
const BW = 166, BH = 241, BR = 15.5;      // boîtier (bord de 8 mm, comme une tablette)
const BD = 6.4, EDGE = 1.0;

function roundedRect(w, h, r, path = new THREE.Shape()) {
  const x = -w / 2, y = -h / 2;
  path.moveTo(x + r, y);
  path.lineTo(x + w - r, y); path.quadraticCurveTo(x + w, y, x + w, y + r);
  path.lineTo(x + w, y + h - r); path.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  path.lineTo(x + r, y + h); path.quadraticCurveTo(x, y + h, x, y + h - r);
  path.lineTo(x, y + r); path.quadraticCurveTo(x, y, x + r, y);
  return path;
}

function makeRenderer(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  return renderer;
}

function makeScene(renderer, rimColor) {
  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight(0xffffff, 1.5); key.position.set(-80, 120, 160); scene.add(key);
  // lumière de contour à la couleur du projet (le téléphone de Ripida a la sienne en cyan)
  const rim = new THREE.PointLight(rimColor, 60000, 0, 2); rim.position.set(170, 60, -120); scene.add(rim);
  const fill = new THREE.PointLight(0xffffff, 9000, 0, 2); fill.position.set(-180, -130, -60); scene.add(fill);
  return scene;
}

function buildFrame() {
  const g = new THREE.Group();
  const metal = new THREE.MeshPhysicalMaterial({ color: 0x45484f, metalness: 1, roughness: 0.32, clearcoat: 0.4, clearcoatRoughness: 0.25 });
  const glassBlack = new THREE.MeshPhysicalMaterial({ color: 0x030304, metalness: 0, roughness: 0.12, clearcoat: 1 });
  const lensGlass = new THREE.MeshPhysicalMaterial({ color: 0x0b0c10, metalness: 0.3, roughness: 0.05, clearcoat: 1 });

  const outline = roundedRect(BW - 2 * EDGE, BH - 2 * EDGE, BR - EDGE);
  outline.holes.push(roundedRect(SW + 0.4, SH + 0.4, SR + 0.2, new THREE.Path()));
  const body = new THREE.ExtrudeGeometry(outline, {
    depth: BD - 2 * EDGE, bevelEnabled: true, bevelThickness: EDGE, bevelSize: EDGE, bevelSegments: 6, curveSegments: 28,
  });
  body.translate(0, 0, -(BD - 2 * EDGE) / 2);
  g.add(new THREE.Mesh(body, metal));
  const front = BD / 2;

  const bezel = roundedRect(BW - 1.6, BH - 1.6, BR - 0.8);
  bezel.holes.push(roundedRect(SW, SH, SR, new THREE.Path()));
  const face = new THREE.Mesh(new THREE.ShapeGeometry(bezel, 32), glassBlack);
  face.position.z = front + 0.25; g.add(face);

  // caméra avant, discrète, au milieu du bord du haut
  const cam = new THREE.Mesh(new THREE.CircleGeometry(1.3, 32), lensGlass);
  cam.position.set(0, SH / 2 + (BH - SH) / 4, front + 0.3); g.add(cam);

  // boutons : marche sur la tranche du haut, volume sur la tranche droite
  const btn = (w, h, x, y) => { const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, 3.2, 4, 0.6), metal); m.position.set(x, y, 0); g.add(m); };
  btn(17, 1.4, BW / 2 - 28, BH / 2 + 0.35);
  btn(1.4, 13, BW / 2 + 0.35, BH / 2 - 34);
  btn(1.4, 13, BW / 2 + 0.35, BH / 2 - 50);
  return g;
}

export function frameOverlay({ screenPx = 380, density = 2.5, rim = 0xa97bff } = {}) {
  const margin = 2.2;
  const fw = BW + 2 * margin, fh = BH + 2 * margin;
  const pxPerMm = (screenPx / SW) * density;
  const canvas = document.createElement('canvas');
  const renderer = makeRenderer(canvas);
  renderer.setSize(Math.round(fw * pxPerMm), Math.round(fh * pxPerMm), false);
  const scene = makeScene(renderer, rim);
  scene.add(buildFrame());
  const cam = new THREE.OrthographicCamera(-fw / 2, fw / 2, fh / 2, -fh / 2, 300, 500);
  cam.position.set(0, 0, 400);
  renderer.render(scene, cam);
  const url = canvas.toDataURL('image/png');
  renderer.dispose();
  return {
    url, w: canvas.width, h: canvas.height,
    left: (-(fw - SW) / 2 / SW) * 100, top: (-(fh - SH) / 2 / SH) * 100,
    width: (fw / SW) * 100, height: (fh / SH) * 100,
    radius: `${(SR / SW) * 100}% / ${(SR / SH) * 100}%`,
  };
}
