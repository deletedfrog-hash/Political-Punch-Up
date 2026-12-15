# Ronald Thump · character study 02

| New Blender render | Approved reference |
|:---:|:---:|
| [![Ronald in a low stance](view-16.png)](view-16.png) | [![Approved character artwork](../a599730c-5242-4d17-992f-f492024395f1.png)](../a599730c-5242-4d17-992f-f492024395f1.png) |

[Open the new render at full size](view-16.png) · [Download the packed Blender file](Ronald.blend)

| New model from the opposite side | Previous model in the earlier studio test |
|:---:|:---:|
| ![Second camera angle](angle.png) | ![Build 20 mesh with studio materials and guard pose](build20-studio.png) |

## Face and silhouette

[![Close view of the revised brow, eyes, cheekbones and swept hair](portrait-render.png)](portrait-render.png)

| First sculpt | Revised sculpt |
|:---:|:---:|
| ![First version](study01.png) | ![Current version](view-16.png) |

## What changed

The second study opens the eyelids, softens the brow shadow, adjusts the nose and cheek contours and broadens the jaw. The crown now carries 1,046 tapered strands. The neck and shoulders are fuller, with a separate clavicle ridge. New glove and boot texture coordinates keep more of the original study background off the gear. Raised laces follow the boot surface.


The model uses new cross sections for the skull, face, neck, torso, arms, legs, boots and kit. The mesh shapes the brow, nose, chin, pectorals and abdomen. Individual curves follow the swept hairline and trace the glove cuffs and gold hems. The boxer stands with his chin raised, hands lowered and feet staggered.

The two texture studies come from the existing source/Ronald.blend file. They retain painted shadows and highlights. The face and torso have procedural microtexture, and the gloves, trunks and boots use different surface roughness. The approved full-body artwork is shown above for comparison.

## Status and handoff

This branch contains a static appearance study. Build 20 still loads its original assets. The 22 separate mesh parts need further work at their joins and UV seams, especially for profile views. The next step after visual review is to refine the shape, prepare continuous deformation topology, bake the materials and fit the skeleton. Animation and phone performance remain untested.

## Reproduction

Open Ronald.blend in Blender 4.3.2. Its two textures are packed. To regenerate from the source files, use Python with NumPy and SciPy in this folder.

```sh
python sculpt.py
SAVE=1 SIZE=64 SPP=40 blender -b --python-exit-code 1 -P build.py -- -16
blender -b Ronald.blend --python-exit-code 1 -P verify.py
```

The verification script reopens the saved model, validates all 22 meshes, checks the packed images and renders the opposite angle and the portrait close-up. Rendering uses Cycles on CPU.
