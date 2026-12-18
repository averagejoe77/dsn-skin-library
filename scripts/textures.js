import { TEXTURES } from "./skins.js";

const TEXTURE_PATH = "modules/dsn-skin-library/textures";
const TEXTURE_PREFIX = "dsnsl-";

/** Dice So Nice draws every face into a square of this size, in a grid that starts at 0,0. */
const CELL = 256;

/** Dice So Nice paints the numbers on its emissive map in this grey. */
const LABEL_GREY = 0x99;

/** Promises for registered textures, by name. */
const registered = new Map();

/** Loaded finish and glow images: {finish, glow}, by texture ID. */
const images = new Map();

export function textureId(name) {
  return TEXTURE_PREFIX + name;
}

async function loadImage(src) {
  const image = new Image();
  image.src = src;
  await image.decode();
  return image;
}

/** Add a texture to Dice So Nice, once, however many skins share it. */
export function registerTexture(dice3d, name) {
  if ( !registered.has(name) ) registered.set(name, loadTexture(dice3d, name));
  return registered.get(name);
}

async function loadTexture(dice3d, name) {
  const { maps, composite = "source-over" } = TEXTURES[name];
  const file = map => maps.includes(map) ? `${TEXTURE_PATH}/${name}-${map}.webp` : "";
  const load = map => maps.includes(map) ? loadImage(file(map)) : null;
  const [finish, glow] = await Promise.all([
    load("finish"),
    load("glow"),
    dice3d.addTexture(textureId(name), {
      name: `DSNSL.Texture.${name}`,
      composite,
      source: `${TEXTURE_PATH}/${name}.webp`,
      bump: file("bump"),
      material: "pristine"
    })
  ]);
  images.set(textureId(name), { ...TEXTURES[name], finish, glow });
}

/** Add the surface finish and glow to a material that uses one of our textures. */
export function finishMaterial(material) {
  const data = material.userData.materialData;
  const texture = images.get(data?.texture?.name);
  // There is no emissive map when Dice So Nice's realistic lighting is off.
  if ( !texture || !material.emissiveMap ) return;

  // The finish goes first: it finds the numbers on the emissive map, which the glow paints over.
  // Someone who picked another material for their dice keeps it.
  if ( texture.finish && (data.material === "pristine") ) applyFinish(material, texture);
  if ( texture.glow ) applyGlow(material, texture, data);
}

/** Draw an image on every face. */
function tile(ctx, image, cell) {
  for ( let y = 0; y < ctx.canvas.height; y += cell ) {
    for ( let x = 0; x < ctx.canvas.width; x += cell ) ctx.drawImage(image, x, y, cell, cell);
  }
}

/** Roughness goes in the green channel and metalness in the blue one, as three.js reads them. */
function finishColor({ rough, metal }) {
  return [255, Math.round(rough * 255), Math.round(metal * 255)];
}

function applyFinish(material, texture) {
  const labels = material.emissiveMap.image;
  const canvas = document.createElement("canvas");
  // Half size is plenty here, and keeps the pixel loop below quick.
  canvas.width = labels.width / 2;
  canvas.height = labels.height / 2;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  const cell = CELL / 2;

  if ( texture.label ) {
    ctx.drawImage(labels, 0, 0, canvas.width, canvas.height);
    const mask = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    tile(ctx, texture.finish, cell);
    const result = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const pixels = result.data;
    const label = finishColor(texture.label);
    for ( let i = 0; i < pixels.length; i += 4 ) {
      if ( !mask[i] ) continue;
      const amount = Math.min(mask[i] / LABEL_GREY, 1);
      for ( let c = 0; c < 3; c++ ) pixels[i + c] += (label[c] - pixels[i + c]) * amount;
    }
    ctx.putImageData(result, 0, 0);
  }
  else tile(ctx, texture.finish, cell);

  // The first square of the grid is the bevels.
  if ( texture.edge ) {
    ctx.fillStyle = `rgb(${finishColor(texture.edge).join(",")})`;
    ctx.fillRect(0, 0, cell, cell);
  }

  // Reaching the class through an existing texture avoids bundling a second copy of three.js.
  const map = new material.map.constructor(canvas);
  map.flipY = false;
  map.anisotropy = material.map.anisotropy;
  material.roughnessMap = material.metalnessMap = map;
  material.roughness = material.metalness = 1;
  material.clearcoat = 0;
  Object.assign(material, texture.material);
  material.addEventListener("dispose", () => map.dispose());
}

function applyGlow(material, texture, data) {
  const canvas = material.emissiveMap.image;
  const ctx = canvas.getContext("2d");
  ctx.save();
  // Colour the grey numbers, then add the texture's light around them.
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = data.foreground;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.globalCompositeOperation = "lighten";
  tile(ctx, texture.glow, CELL);
  // Bevels do not glow.
  ctx.globalCompositeOperation = "source-over";
  ctx.fillStyle = "#000000";
  ctx.fillRect(0, 0, CELL, CELL);
  ctx.restore();

  material.emissiveMap.needsUpdate = true;
  material.emissive.set(0xffffff);
  material.emissiveIntensity = texture.glowIntensity ?? 1;
}
