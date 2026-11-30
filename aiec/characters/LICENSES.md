# License register — characters (blueprint: "Preserve source files, licenses…")

Copy this table into `D:\AIEC_MOVIE\16_LICENSES_AND_CREDITS\` with the final project.

| Item | Source | License | Used for |
|---|---|---|---|
| MakeHuman base mesh hm08 (`3dobjs/base.obj`) | MPFB 2.0.18 data folder, extensions.blender.org (sha256 `c075b3e9…2dad`) | CC0 (stated in the file header) | Body topology, UVs, joints |
| MakeHuman morph targets (`targets/macrodetails`, detail targets, `targets/expression/units`) | same | CC0 ("All core assets are shared under Creative Commons, CC0" — static.makehumancommunity.org/about/license.html, checked 30 Nov 2026) | Body shape, faces, lip-sync shape keys |
| Rig + skin weights (`rigs/standard/*.game_engine.json`) | same | CC0 (`"license": "CC0"` in the weights file) | 53-bone rig, weights |
| MakeHuman system assets (skins, eyes, eyebrows, eyelashes, teeth, tongue, hair, clothes, shoes) | files2.makehumancommunity.org `makehuman_system_assets_cc0.zip` (sha256 `b542127a…0107`) | CC0 (`packs/makehuman_system_assets.json` lists `"license": "CC0"` for every asset) | Look of all 12 characters |
| MPFB add-on **code** | — | GPL-3.0 | **Not used.** Only the `data/` folder is extracted; `aiec/characters/mh.py` (own code) reads it |
| `aiec/characters/*.py` | this repository | project code | Loader, cast builder, lip-sync, dialogue shot |

CC0 means no fee, no attribution, no copyright notice required; credits are still
recommended ("Characters built with MakeHuman CC0 assets").

Not used on purpose: asset packs marked CC-BY (`suits03/04`, `hair02/03`) — they would
need on-screen attribution. Five system outfits (`male_casualsuit02/04/06`,
`female_casualsuit01/02`) carry the MakeHuman logo on the shirt and are not cast
(`male_casualsuit06` was caught on the cast sheet on 30 Nov 2026 and replaced for CHAR_DESHMUKH).
The other textures have a small "© www.makehuman.org" mark only in unused UV corners, which does
not land on any garment; re-check any new outfit on a lineup render before it is cast.
