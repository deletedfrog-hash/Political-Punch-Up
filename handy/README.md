# Handy Burntham • study 04

[Open the packed Blender master](Handy.blend)

![Portrait views](portrait.jpg)
![Full body](full.jpg)

On handy-sculpt, this static study adapts the body, glove and boot construction, swept hair guides and studio from [Ronald Refinement 4](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/c38b1dcc57ae04960887a24f55b8c3a239a9edd1/ronald). The new face uses shaped geometry and projected colour from the supplied front photograph. Graphite and gold trunks and the glasses are proposals. Frames are separate curves. The portrait retains some traces of the original glasses. Eyes are textured, with no independent eye motion.

Blender 4.3.2 reopened the saved master in isolation, validated 24 meshes and checked all three image files were packed. Cycles rendered front and angled views. No rig or game integration. Study 04 adds 1,650 strands across the crown and smooths the neck. The previews use 32 control points per additional strand. The saved master uses 14 for file size. The neck still has a visible colour transition. Check the likeness from the side before rigging. The second reference is pending.

## Reproduce

Place the linked Ronald.blend, handy.py and [the front photograph](../references/handy-burntham-front.jpg) renamed ref.jpg together. Run in that directory on Linux.

```sh
LABEL=master SAVE=1 SPP=18 WIDTH=520 VIEWS=F0,0,40,F32 blender -b Ronald.blend -P handy.py
blender -b Handy.blend --python-exit-code 1 -P verify.py
```

[First projection](first.jpg) · [Frame and kit test](second.jpg)

Portrait by Alecsandra Dragoi / No 10 Downing Street, © Crown copyright. [Source](https://commons.wikimedia.org/wiki/File:Prime_Minister_Andy_Burnham_portrait_(cropped).jpg) under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

[Previous study with original crown and neck](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/747ae41e568d74c1e7a5decd7151bd804b9d30cd/handy)
