# Ronald Thump · character study 03

| New Blender render | Approved reference |
|:---:|:---:|
| [![Ronald in a low stance](view-16.png)](view-16.png) | [![Approved character artwork](../a599730c-5242-4d17-992f-f492024395f1.png)](../a599730c-5242-4d17-992f-f492024395f1.png) |

[Open the new render at full size](view-16.png) · [Download the packed Blender file](Ronald.blend)

## Head, gloves and boots

[![Face and swept hair](portrait-render.png)](portrait-render.png)

| Boxing glove | High-top boot |
|:---:|:---:|
| [![Cuff and thumb detail](glove.png)](glove.png) | [![Sole and lacing detail](boot.png)](boot.png) |

| Study 02 | Study 03 |
|:---:|:---:|
| ![Previous study](study02.png) | ![Current study](view-16.png) |

[Opposite angle](angle.png) · [First sculpt](study01.png) · [Earlier Build 20 studio test](build20-studio.png)

## What changed

The third study rounds the crown and temples, shapes the ear rim and inner bowl, and softens the jaw transition. The glove now has a curved thumb, a recessed palm channel, broader padding and a rolled wrist opening. The white high-tops use a new heel, instep and toe profile, raised crossed laces, eyelets, a red welt and a dark outsole. The ankle star and red and navy bands use separate material regions.

Gloves, thumbs, wrist cuffs, socks and boots use no image textures. The stars, lettering and boot stripes are separate geometry. Keep the leather base color free of highlights when exporting. Lighting should come from the runtime.

The two texture studies come from the existing source/Ronald.blend file. They retain painted shadows and highlights. The face and torso have procedural microtexture, and the gloves, trunks and boots use different surface roughness. The approved full-body artwork is shown above for comparison.

## Status and handoff

This branch contains a static appearance study. Build 20 still loads its original assets. The 22 primary mesh parts and 18 applique meshes need further work at their joins and UV seams, especially for profile views. The next step after visual review is to refine the shape, prepare continuous deformation topology, bake the materials and fit the skeleton. Animation and phone performance remain untested.

## Reproduction

Open Ronald.blend in Blender 4.3.2. Its two textures are packed. To regenerate from the source files, use Python with NumPy and SciPy in this folder.

```sh
python sculpt.py
SAVE=1 SIZE=62 SPP=36 blender -b --python-exit-code 1 -P build.py -- -16
blender -b Ronald.blend --python-exit-code 1 -P verify.py
```

The verification script reopens the saved model, validates all 40 meshes and checks the equipment for image texture nodes, checks the packed images and renders the opposite angle and separate head, glove and boot close-ups. Rendering uses Cycles on CPU.
