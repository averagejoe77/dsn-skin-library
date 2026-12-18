import { registerAnalytics } from "./analytics.js";
import { SKINS } from "./skins.js";
import { finishMaterial, registerTexture, textureId } from "./textures.js";

const MODULE_ID = "dsn-skin-library";

/** Dice So Nice's own number sizes, which fontScale multiplies. */
const BASE_FONT_SCALE = {
  d2: 1, d3: 1.3, d4: 1, d5: 1, d6: 1.3, d7: 0.5, d8: 1.1, d10: 1, d12: 1.1,
  d14: 0.5, d16: 0.5, d20: 1, d24: 1, d30: 0.75, d100: 0.75
};

function scaleFonts(factor) {
  return Object.fromEntries(Object.entries(BASE_FONT_SCALE).map(([die, scale]) => [die, scale * factor]));
}

async function registerSkin(dice3d, skin, group) {
  // Dice So Nice looks the texture up while adding the colorset, so it has to be loaded first.
  await registerTexture(dice3d, skin.texture);
  await dice3d.addColorset({
    name: `${MODULE_ID}.${skin.id}`,
    description: `DSNSL.Skin.${skin.id}`,
    category: `DSNSL.Group.${group}`,
    texture: textureId(skin.texture),
    material: "pristine",
    foreground: skin.foreground,
    background: skin.background,
    outline: skin.outline,
    edge: skin.edge,
    font: skin.font,
    fontScale: scaleFonts(skin.fontScale)
  });
}

Hooks.once("init", registerAnalytics);

Hooks.once("diceSoNiceReady", dice3d => {
  for ( const [group, skins] of Object.entries(SKINS) ) {
    for ( const skin of skins ) {
      registerSkin(dice3d, skin, group).catch(err => {
        console.error(`${MODULE_ID} | Could not add the skin "${skin.id}"`, err);
      });
    }
  }
});

// Dice So Nice calls this once for each die material it builds, before it is first drawn. A colorset
// can only describe colour and height, so the metal, gloss and glow are added here.
Hooks.on("diceSoNiceOnMaterialReady", material => {
  try {
    finishMaterial(material);
  } catch(err) {
    console.error(`${MODULE_ID} | Could not finish a dice material`, err);
  }
});
