# Dice So Nice Skin Library

![Latest Downloads](https://dungeonsandderps.com/badges/badge.php?repo=dsn-skin-library&type=downloads)
![Current Version](https://dungeonsandderps.com/badges/badge.php?repo=dsn-skin-library&type=version)
![Foundry Compatibility](https://dungeonsandderps.com/badges/badge.php?repo=dsn-skin-library&type=foundry)

Thirty-nine themed skins for [Dice So Nice!](https://foundryvtt.com/packages/dice-so-nice), with real metal, glaze and glow.

<img src="images/preview.webp" alt="Every skin on a d20, d12, d10, d8, d6 and d4" width="900">

| Group | Skins |
|---|---|
| Materials & Magic | Molten Core, Eldritch Pact, Astral Sea, Kintsugi Ivory, Kintsugi Onyx, Damascus Steel, Malachite, Frostbound, Faerie Opal, Verdigris |
| Elements | Acid, Air, Cold, Earth, Fire, Force, Ice, Lightning, Necrotic, Poison, Psychic, Radiant, Thunder, Water |
| Chromatic Dragons | Black, Blue, Green, Red, White |
| Metallic Dragons | Brass, Bronze, Copper, Gold, Silver |
| Gem Dragons | Amethyst, Crystal, Emerald, Sapphire, Topaz |

## Using a skin

1. Enable **Dice So Nice!** and **Dice So Nice Skin Library** in your world.
2. Open the Dice So Nice settings and go to the dice appearance.
3. Pick a theme from one of the **Skin Library** groups. Leave texture, material and font on their automatic choices to get the skin as designed.

With Dice So Nice 6.3 or later, the GM can also give each damage type its own skin: open **Configure Dice Roles** in the Dice So Nice settings and set the Fire role to the Fire skin, and so on.

Each player picks their own. The textures are also in the texture list, so you can combine them with your own colors.

Metal, glaze and glow need Dice So Nice's realistic lighting. Without it the skins still work, but look flatter.

## Adding a skin

Skins are listed in `scripts/skins.js`. A new color of an existing texture is one line in a group of `SKINS`, plus its name in `lang/en.json`. `dragonhide`, `dragonplate` (metal) and `dragongem` are made for this: they take on whatever `background` you give them.

For a new texture, put a 256x256 `<name>.webp` in `textures` and describe it in `TEXTURES`. It can have these extra maps:

| File | Contents |
|---|---|
| `<name>-bump.webp` | Height, white is high |
| `<name>-finish.webp` | Green is roughness, blue is metalness |
| `<name>-glow.webp` | Light given off, black for none |

The included textures are all drawn by `tools/generate_textures.py` (Python with numpy and Pillow).

## Anonymous usage data
So I can see how many games are actively using the module, the primary GM's client sends a small anonymous ping when the world loads, every 30 minutes while it is open, and when it closes. It contains a randomly generated world id, the module name, the module, Foundry, and game system versions, and the client language. No account information, world content, or player data is sent. GMs can turn it off in the module settings by unchecking **Share anonymous usage data**.
