# Ronald Thump · character study 04

| New Blender render | Approved reference |
|:---:|:---:|
| [![Ronald in a low stance](view-16.png)](view-16.png) | [![Approved character artwork](../a599730c-5242-4d17-992f-f492024395f1.png)](../a599730c-5242-4d17-992f-f492024395f1.png) |

[Open the new render at full size](view-16.png) · [Download the packed Blender file](Ronald.blend)

## Glove placement

| Back of glove | Inside view with torso hidden |
|:---:|:---:|
| [![Dorsal glove panel](glove.png)](glove.png) | [![Attached thumb from the palm side](palm.png)](palm.png) |

The thumb starts at the inside edge of each cuff and wraps toward the palm. Both hands are mirrored. The thumb and pad remain separate intersecting shells. The inside view isolates one glove so the body does not hide the thumb.

## Head and neck

| Study 03 | Study 04 |
|:---:|:---:|
| ![Previous jaw](oldhead.png) | [![Continuous jaw and throat](portrait-render.png)](portrait-render.png) |
| ![Previous glove](oldglove.png) | ![New glove](glove.png) |
| ![Previous figure](study03.png) | ![Current figure](view-16.png) |

The jaw and neck now share a continuous surface. The underside of the chin transitions into the throat lower than the nape. Skin color was checked against sampled chest, abdomen and face areas in the approved full-body PNG. Lighting and the different poses still affect those comparisons.

[Opposite angle](angle.png) · [Boot detail from study 03](boot.png) · [First sculpt](study01.png)

Gloves, thumbs, wrist cuffs, socks and boots use no image textures. The stars, lettering and boot stripes are separate geometry. Keep the leather base color free of highlights when exporting. Lighting should come from the runtime.

The two texture studies come from the existing source/Ronald.blend file. They retain painted shadows and highlights. The face and torso have procedural microtexture, and the gloves, trunks and boots use different surface roughness. The approved full-body artwork is shown above for comparison.

## Status and handoff

This branch contains a static appearance study. Build 20 still loads its original assets. The 21 primary mesh parts and 18 applique meshes need further work at their joins and UV seams, especially for profile views. The next step after visual review is to refine the shape, prepare continuous deformation topology, bake the materials and fit the skeleton. Animation and phone performance remain untested.

## Reproduction

Open Ronald.blend in Blender 4.3.2. Its two textures are packed. To regenerate from the source files, use Python with NumPy and SciPy in this folder.

```sh
python sculpt.py
python fit_check.py
SAVE=1 SIZE=62 SPP=36 blender -b --python-exit-code 1 -P build.py -- -16
blender -b Ronald.blend --python-exit-code 1 -P verify.py
```

The verification script reopens the saved model, validates all 39 meshes and checks the equipment for image texture nodes, checks the packed images and renders the opposite angle and separate head, dorsal glove and palm close-ups. Rendering uses Cycles on CPU.
