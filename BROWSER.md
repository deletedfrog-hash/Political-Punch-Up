# Political Punch-Up browser build

Run `python3 -m http.server 3000` from the repository root and open http://localhost:3000/. Babylon.js and its glTF loader are bundled locally at version 7.54.3.

Drag to rotate the preview. Select Start fight or press Enter. Move with WASD or arrow keys, jab with J, cross with K, uppercut with U, body punch with L, hold Space for high guard or B for low guard and press R to restart. Touch controls are available.

| Fighter | Runtime model | Blender 4.3 source |
| --- | --- | --- |
| Kier Starman (player) | assets/blue-boxer.glb | source/Kier.blend |
| Ronald Thump (CPU) | assets/red-boxer.glb | source/Ronald.blend |

The two original PNGs in the repository root are the approved appearance references. The Blender files contain packed textures. Keep the animation names Guard, Step, Block, Jab, Cross, Uppercut and Recoil when exporting replacements. The game calculates knockout floor contact from the posed meshes. Cannon-es drives jointed falls with heel and toe contact on each lower leg. Punches track the animated gloves.

## Build 20 testing

Use Test sound and Fullscreen on the preview before starting. Fighter introductions and referee calls use bundled Piper en_GB-alan-medium clips. The count also appears as a number. Tap Get Up or press Space repeatedly before ten to recover. Restart clears bruises and cuts.

Check knockdowns near the flexible ropes and in corners as well as at centre ring. The boots retain their animated ankle pose throughout the fall.
