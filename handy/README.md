# Handy Burntham • Study 07

[Packed Blender master](Handy.blend) · [Full body](full.jpg)

![Blender glasses close-up](portrait.jpg)

The body and kit are carried over from Study 04. The revised face has new orbital, nose, cheek, lip and chin contours. The colour test in Study 05 still relied on a small portrait with glasses. This version uses a generated front and side texture based on the supplied photograph. The profile is inferred. Dark rectangular frames are in the removable Eyewear collection. The face and body are unchanged from Study 06. Eye detail is in the texture. The head is static, with no facial rig.

The glasses are for visual review. In-ring use remains undecided. Check the side view and neck under game lighting before rigging. Build 20 and Ronald Refinement 4 are unchanged.

## Source and verification

Blender 4.3.2, Cycles. To reproduce Study 07, download [Study 06](https://github.com/deletedfrog-hash/Political-Punch-Up/blob/31959307288f3d1a8ebcfbb3e3fc0e1a2eb8b48d/handy/Handy.blend) as six.blend and run `blender -b six.blend -P glasses.py`. Reopening Handy.blend restores the full-body camera.

### Underlying Study 06
 To rebuild, place [Ronald.blend](https://github.com/deletedfrog-hash/Political-Punch-Up/blob/c38b1dcc57ae04960887a24f55b8c3a239a9edd1/ronald/Ronald.blend), handy.py and skin.jpg together. The skin texture is packed into Handy.blend and can be extracted with Blender's Unpack Resources.

```sh
LABEL=face SAVE=1 WIDTH=600 SPP=22 VIEWS=F0,0,35 blender -b Ronald.blend -P handy.py
blender -b Handy.blend --python-exit-code 1 -P verify.py
```

[Study 01](first.jpg) · [Study 02](second.jpg) · [Study 04 with frames](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/a197e4a675a5bdfd2bbae6aefba17e9810bc3f87/handy)

[Original photograph](../references/handy-burntham-front.jpg) by Alecsandra Dragoi / No 10 Downing Street, © Crown copyright. [Source](https://commons.wikimedia.org/wiki/File:Prime_Minister_Andy_Burnham_portrait_(cropped).jpg) under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
