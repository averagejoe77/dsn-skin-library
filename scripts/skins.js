/**
 * Textures, by file name in /textures.
 *
 * maps       extra image maps that exist next to <name>.webp: "bump", "finish" and/or "glow".
 * composite  how Dice So Nice blends the texture with the skin's background colour. "source-over"
 *            shows the texture as drawn, "multiply" tints it.
 * label      surface of the numbers: {rough, metal}, both 0..1. Defaults to the face's own surface.
 * edge       surface of the bevels between faces. Defaults to the face's own surface.
 * glowIntensity  brightness of the glow, 1 by default.
 * material   properties set on the three.js MeshPhysicalMaterial.
 */
export const TEXTURES = {
  "air": {
    maps: ["bump", "finish"],
    label: { rough: 0.5, metal: 0 }
  },
  "earth": {
    maps: ["bump", "finish"],
    label: { rough: 0.6, metal: 0 }
  },
  "ice": {
    maps: ["bump", "finish"],
    label: { rough: 0.45, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "water": {
    maps: ["bump", "finish"],
    label: { rough: 0.45, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "acid": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.6,
    label: { rough: 0.5, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "cold": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.6,
    label: { rough: 0.5, metal: 0 }
  },
  "fire": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.7,
    label: { rough: 0.5, metal: 0 }
  },
  "force": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.65,
    label: { rough: 0.5, metal: 0 }
  },
  "lightning": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.75,
    label: { rough: 0.5, metal: 0 }
  },
  "necrotic": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.6,
    label: { rough: 0.5, metal: 0 }
  },
  "poison": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.65,
    label: { rough: 0.5, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "psychic": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.65,
    label: { rough: 0.5, metal: 0 }
  },
  "radiant": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.6,
    label: { rough: 0.5, metal: 0 },
    edge: { rough: 0.28, metal: 1 }
  },
  "thunder": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.7,
    label: { rough: 0.5, metal: 0 }
  },
  "molten": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.75,
    label: { rough: 0.6, metal: 0 }
  },
  "kintsugi-ivory": {
    maps: ["bump", "finish"],
    label: { rough: 0.2, metal: 0 },
    edge: { rough: 0.28, metal: 1 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "kintsugi-onyx": {
    maps: ["bump", "finish"],
    label: { rough: 0.4, metal: 0.5 },
    edge: { rough: 0.28, metal: 1 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "dragonhide": {
    maps: ["bump", "finish"],
    composite: "multiply",
    label: { rough: 0.45, metal: 0.35 }
  },
  "dragonplate": {
    maps: ["bump", "finish"],
    composite: "multiply",
    label: { rough: 0.5, metal: 0.2 }
  },
  "dragongem": {
    maps: ["bump", "finish"],
    composite: "multiply",
    label: { rough: 0.4, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3, iridescence: 0.4, iridescenceIOR: 1.5 }
  },
  "astral": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.6,
    label: { rough: 0.3, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "damascus": {
    maps: ["bump", "finish"],
    label: { rough: 0.7, metal: 0 }
  },
  "malachite": {
    maps: ["bump", "finish"],
    label: { rough: 0.4, metal: 0.35 },
    edge: { rough: 0.28, metal: 1 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "frost": {
    maps: ["bump", "finish"],
    label: { rough: 0.35, metal: 0 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3 }
  },
  "eldritch": {
    maps: ["bump", "finish", "glow"],
    glowIntensity: 0.7,
    label: { rough: 0.6, metal: 0 }
  },
  "opal": {
    maps: ["bump", "finish"],
    label: { rough: 0.3, metal: 0 },
    edge: { rough: 0.25, metal: 1 },
    material: { clearcoat: 0.35, clearcoatRoughness: 0.3, iridescence: 1, iridescenceIOR: 1.7 }
  },
  "verdigris": {
    maps: ["bump", "finish"],
    label: { rough: 0.6, metal: 0 }
  }
};

/**
 * Skins, by the group they are listed under. The keys of the groups and the `id` of each skin are
 * also the keys of their names in /lang.
 *
 * foreground  numbers          background  base colour (tints the texture when it is "multiply")
 * outline     around numbers   edge        bevels between faces
 * fontScale   multiplies Dice So Nice's normal number size
 */
export const SKINS = {
  materials: [
    { id: "molten-core", texture: "molten", foreground: "#fff0b8", background: "#1a1210", outline: "none", edge: "#241a17", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "eldritch-pact", texture: "eldritch", foreground: "#dcffe9", background: "#12181a", outline: "none", edge: "#161d1e", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "astral-sea", texture: "astral", foreground: "#f2f4ff", background: "#0c0a24", outline: "none", edge: "#1a1440", font: "Bruno Ace", fontScale: 0.95 },
    { id: "kintsugi-ivory", texture: "kintsugi-ivory", foreground: "#1b2a4a", background: "#f3ece0", outline: "none", edge: "#e0a93c", font: "Amiri", fontScale: 1.2 },
    { id: "kintsugi-onyx", texture: "kintsugi-onyx", foreground: "#f0c050", background: "#0c0d12", outline: "none", edge: "#e0a93c", font: "Amiri", fontScale: 1.2 },
    { id: "damascus-steel", texture: "damascus", foreground: "#0d0f12", background: "#8d949c", outline: "none", edge: "#aab1b8", font: "Modesto Condensed", fontScale: 1.4 },
    { id: "malachite", texture: "malachite", foreground: "#ffe08a", background: "#06553a", outline: "#01140e", edge: "#d9a441", font: "Amiri", fontScale: 1.2 },
    { id: "frostbound", texture: "frost", foreground: "#0a2a4a", background: "#8fd0ea", outline: "none", edge: "#e8f8ff", font: "Signika", fontScale: 1.05 },
    { id: "faerie-opal", texture: "opal", foreground: "#4a1d6b", background: "#f4eff4", outline: "none", edge: "#e8b8a0", font: "Amiri", fontScale: 1.2 },
    { id: "verdigris", texture: "verdigris", foreground: "#fff1dc", background: "#b5683c", outline: "#16261f", edge: "#c47a4b", font: "Modesto Condensed", fontScale: 1.35 }
  ],
  elements: [
    { id: "acid", texture: "acid", foreground: "#fbffe0", background: "#4c7204", outline: "#1a2600", edge: "#3f5f05", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "air", texture: "air", foreground: "#12395c", background: "#86c4e6", outline: "#f2fbff", edge: "#e4f5fc", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "cold", texture: "cold", foreground: "#f2fbff", background: "#0f4480", outline: "none", edge: "#9fdcf5", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "earth", texture: "earth", foreground: "#fff0d2", background: "#6b4527", outline: "#1e1008", edge: "#4a2f1b", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "fire", texture: "fire", foreground: "#fff2c4", background: "#4a0a02", outline: "#2a0500", edge: "#3a0a03", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "force", texture: "force", foreground: "#f1edff", background: "#24115a", outline: "none", edge: "#5a3bd0", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "ice", texture: "ice", foreground: "#f4feff", background: "#0b5a70", outline: "#02202c", edge: "#bfeef6", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "lightning", texture: "lightning", foreground: "#f4f8ff", background: "#1d2450", outline: "none", edge: "#2a3570", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "necrotic", texture: "necrotic", foreground: "#d8fff0", background: "#3a383f", outline: "#0a070c", edge: "#1a141d", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "poison", texture: "poison", foreground: "#eaffd0", background: "#2c1245", outline: "#0c0414", edge: "#1f5c26", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "psychic", texture: "psychic", foreground: "#fff0fa", background: "#5c0f5e", outline: "#24022a", edge: "#a32a86", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "radiant", texture: "radiant", foreground: "#fffbe6", background: "#b86e0a", outline: "#4a2600", edge: "#e0a93c", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "thunder", texture: "thunder", foreground: "#effaff", background: "#22384a", outline: "#08121a", edge: "#2d5266", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "water", texture: "water", foreground: "#eefcff", background: "#06508a", outline: "#021a38", edge: "#1a86b0", font: "Modesto Condensed", fontScale: 1.35 }
  ],
  chromatic: [
    { id: "dragon-black", texture: "dragonhide", foreground: "#b9f24d", background: "#383c46", outline: "#070905", edge: "#191b20", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-blue", texture: "dragonhide", foreground: "#e6f0ff", background: "#2259d6", outline: "#040b24", edge: "#12348a", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-green", texture: "dragonhide", foreground: "#ffe08c", background: "#1b9a48", outline: "#03180a", edge: "#0f5a2a", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-red", texture: "dragonhide", foreground: "#ffd27a", background: "#c01818", outline: "#1c0303", edge: "#7a0d0d", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-white", texture: "dragonhide", foreground: "#17324d", background: "#eef4f8", outline: "none", edge: "#a9bccb", font: "Modesto Condensed", fontScale: 1.35 }
  ],
  metallic: [
    { id: "dragon-brass", texture: "dragonplate", foreground: "#2e1d06", background: "#f2c770", outline: "none", edge: "#a8803a", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-bronze", texture: "dragonplate", foreground: "#ffe9b8", background: "#a06c34", outline: "#1c1004", edge: "#6b4520", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-copper", texture: "dragonplate", foreground: "#fff0dc", background: "#ec7040", outline: "#2e0f04", edge: "#8a3716", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-gold", texture: "dragonplate", foreground: "#2e1400", background: "#ffb91f", outline: "none", edge: "#a8700c", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-silver", texture: "dragonplate", foreground: "#1b232e", background: "#e8eef5", outline: "none", edge: "#98a3af", font: "Modesto Condensed", fontScale: 1.35 }
  ],
  gem: [
    { id: "dragon-amethyst", texture: "dragongem", foreground: "#f6eaff", background: "#9348ea", outline: "#1d0638", edge: "#54209a", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-crystal", texture: "dragongem", foreground: "#2b3a66", background: "#eaf3ff", outline: "none", edge: "#b5c8e6", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-emerald", texture: "dragongem", foreground: "#eafff4", background: "#0fb37c", outline: "#01271a", edge: "#067050", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-sapphire", texture: "dragongem", foreground: "#e8f1ff", background: "#2463f0", outline: "#03103a", edge: "#0f358f", font: "Modesto Condensed", fontScale: 1.35 },
    { id: "dragon-topaz", texture: "dragongem", foreground: "#3d1a00", background: "#ffa726", outline: "none", edge: "#b06a08", font: "Modesto Condensed", fontScale: 1.35 }
  ]
};
