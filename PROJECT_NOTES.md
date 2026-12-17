# Political Punch-Up | Build 20 handoff

## Current session • Original browser game

Return to Build 20 on [browser-development](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/browser-development) with Kier and Ronald. [Handy Study 07](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/1b90bdda7adcaab6873212869dbab2d323b64e5c/handy) is saved separately on handy-sculpt. The Study 06 face and body are unchanged. Removable glasses are in the Eyewear collection. The packed model reopened and rendered successfully. In-ring use remains undecided. Keep Handy separate from Build 20.

## Owner decision • Game engine

Use [UPBGE](https://upbge.org/), the Blender-integrated game engine, as the primary engine for PC development. The Android engine remains undecided. Preserve Build 20 as the playable Babylon.js baseline and Ronald Refinement 4 as the character baseline. The UPBGE port has not yet been built.

## Owner decision • Five boxing venues

These are the five selected rings for Political Punch-Up. The list is confirmed. The arenas still need to be built. The historical details below are the owner's design references.

| Ring | Location | Boxing history and atmosphere |
| --- | --- | --- |
| Madison Square Garden | New York City, USA | “The Mecca of Boxing.” The Garden has hosted fights since 1879. Its historic 1925–2007 ring is preserved at the International Boxing Hall of Fame. |
| MGM Grand Garden Arena | Las Vegas, USA | Home of Floyd Mayweather Jr. vs. Manny Pacquiao in 2015, a record-setting pay-per-view event. |
| Caesars Palace | Las Vegas, USA | The glamour of 1980s outdoor prizefights and later heavyweight classics including Evander Holyfield vs. Riddick Bowe. |
| Wembley Stadium | London, England | Heavyweight fights in front of crowds of up to 90,000. |
| Blue Horizon | Philadelphia, USA | An intimate 1,346-seat hall ranked the number-one boxing venue by *The Ring* magazine. |

## Next boxer • Handy Burntham

The owner chose **Handy Burntham** as the ring name for the Andy Burnham parody. His catchphrase is **“I will tax you!”** [Handy Study 06](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/31959307288f3d1a8ebcfbb3e3fc0e1a2eb8b48d/handy) on `handy-sculpt` includes the packed Blender master, source and front and angled Cycles renders. The owner wants the body retained and the face improved. Study 06 reshapes the face and uses a generated texture based on the supplied front photo. The glasses are off for review. The side view is inferred. The likeness and graphite kit await review. Blender 4.3.2 reopened the file, validated 24 meshes and two packed textures and confirmed unchanged torso vertices. Next check the shadow over one eye and the colour transition beneath the jaw. Eyes are textured and the study is unrigged. The playable baseline and Ronald Refinement 4 remain unchanged.

The owner supplied two likeness references for Handy.

- [Outdoor portrait, front view](references/handy-burntham-front.jpg) — Use this view to check the broad forehead, close-set brow creases, thick eyebrows, dark rectangular glasses, straight mouth and rounded chin. The hair sweeps across the forehead and greys at the temples.
- Studio portrait, slight three-quarter view (original file pending) — Grey backdrop, navy suit, burgundy tie and one hand in a pocket. Use this angle to check the projection of the nose, how the frames sit against the temples, the cheek folds and the jawline below the ear.

The portraits establish his likeness. Whether Handy wears glasses in the ring remains open.

Outdoor photo by Alecsandra Dragoi / No 10 Downing Street, © Crown copyright. [Wikimedia Commons crop, 250 × 333](https://commons.wikimedia.org/wiki/File:Prime_Minister_Andy_Burnham_portrait_(cropped).jpg), [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

Earlier suggestions awaiting approval include the nickname “The King of the North”, Greater Manchester billing and yellow and black shorts with a Manchester worker bee. Proposed moves include “The Northern Powerhouse” and “The Bee Network Blitz”.

## Between-round cutscene reference • ROUND 2

The owner selected a ringside photograph for the transition into the next round. The original photo is pending upload to `references/`.

The elevated wide shot looks diagonally across a blue canvas. Just right of centre, a ring attendant in gold holds a white card overhead with ROUND above a large black 2. Red, white and dark ropes cross the foreground. Both corner teams are busy behind the attendant, with spectators in the darker rows beyond the ring.

For later rounds, change the numeral to the upcoming round. Keep the full card clear of the ropes and in frame as the attendant walks.

## Current character priority

The owner wants substantial improvements to Ronald Thump’s head, boxing gloves and boots. Compare the [Blender studies](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/ronald-sculpt/ronald) to the [approved reference](references/ronald-thump.png). The studies are separate from playable Build 20.

**Owner lighting direction.** Leave highlights on the gloves to the game engine. Keep the red leather free of painted reflections, especially across the knuckles. Check the boots and socks from the side for remnants of earlier renders, broken stripes and texture seams.

**Refinement 4 saved.** The owner described this version as “much better” and requested that it be preserved. Use [the saved model and comparisons at c38b1dc](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/c38b1dcc57ae04960887a24f55b8c3a239a9edd1/ronald) as the starting point for further work. The thumbs curve from the wrists toward the palms, the jaw and neck share one surface, and the skin tone was checked against the approved reference. Blender verified 39 meshes and two packed images. Review the neck-to-shoulder transition before rigging. This is a static study. Runtime lighting, deformation and Android performance remain untested.

## Where we left off

The owner is happy with gameplay progress and dissatisfied with the boxers' visual quality. Realistic adult fighters were requested from the start. The current models look too childlike and toy-like. The next priority is a visible improvement in character quality. Avoid repeating the engine comparison or asking the owner to reconstruct this history.

The working browser game is on [browser-development](https://github.com/deletedfrog-hash/Political-Punch-Up/tree/browser-development). Preserve [Build 20](https://github.com/deletedfrog-hash/Political-Punch-Up/commit/969d29716cc40f0ac88392d9937d26bb2d15908f) as a baseline. Read BROWSER.md there for controls, asset references and tests. The separate development branch documents Stage 1. Main holds the project overview.

Build 20 uses Babylon.js and Cannon-es. It includes animated glove contact, voiced introductions and counts, Get Up recovery, fullscreen, touch controls, bruises, cuts and stabilised boots during falls. Retest knockdowns at centre ring, against ropes and in corners after model changes.

## Proposed Build 21 visual work

1. Inspect the two approved PNG references and Blender sources on browser-development. Kier Starman (player) uses source/Kier.blend and assets/blue-boxer.glb. Ronald Thump (CPU) uses source/Ronald.blend and assets/red-boxer.glb. Measure triangle counts, texture dimensions and material maps. These remain unverified.
2. Improve one boxer first. Preserve the approved likeness and aim for the realism of a professional sports game. Prioritise adult proportions, anatomy, facial structure, skin, hair, eyes, sweat, gloves, shorts and boots. Check lighting and shadows at gameplay distance and close up.
3. Show matching before and after views for feedback before rolling changes out to both fighters. Preserve rig compatibility and animation names from BROWSER.md. Verify glove contact and floor contact.
4. Build high-detail masters first and derive lighter versions for mobile. Test performance on target devices. 4K face and body maps and 60 FPS were suggestions, pending measurement. The current 1024 shadow map and pixel ratio cap of 2 do not establish boxer texture resolution.

## Decisions still open

PC and Android remain the targets. Godot remains an option for the Android port. Its [Blender importer](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) uses Blender to convert .blend assets to glTF. Keep Blender source assets reusable. A Godot port would require separate work on gameplay logic, physics and touch controls. Verify UPBGE Android game export and device performance independently of Blender editor availability on Android.

Kaggle and Colab were discussed for temporary GPU work. Cloudflare Pages with R2 was suggested for hosting the browser game. No host was selected. No Build 21 implementation was made during this discussion.


## Kaggle GPU test follow-up (15 December 2026)

On `photorealistic-development` at `be1eac5`, [GitHub Actions run 49511551947](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49511551947) submitted [Kaggle notebook version 1](https://www.kaggle.com/code/deletedfrog/political-punch-up-gpu-smoke) at 09:48 UTC. Kaggle still reported QUEUED at 09:58 UTC. GitHub stopped polling after 24 checks and marked the run failed. No artifact was uploaded. The GPU result remains unknown.

Do not rerun the original submission. On photorealistic-development, commit aa3d3d1 changed kaggle-smoke.yml to check the existing notebook only. [Status run 49515042247](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49515042247) and its repeat check both succeeded. Kaggle was still QUEUED at 10:11:31 UTC. The owner saw T4 ×2 queued. The [10:11 check](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49515042247/job/152441944566) skipped artifact upload because the test was still queued.

### Monitoring and next steps

The Kaggle GPU Test Monitor was enabled for hourly checks, with the next check scheduled for 10:49 UTC on 15 December 2026. The hourly monitor now updates these notes and notifies the owner when it detects a state change, including running, completion, failure or cancellation. It also reports monitoring or note-writing problems. Unchanged pending checks stay silent.

For a fresh status, rerun only “Check existing Kaggle test” in run 49515042247. A green check can mean the notebook is still waiting. Before reporting a pass, confirm Kaggle returned COMPLETE, the workflow verified the GPU name and `passed: true` in `gpu-smoke.json`, and the artifact uploaded successfully. Record the result here and stop the monitor after reporting it.

## Kaggle restart (15 December 2026)

The owner accidentally closed Kaggle and reported a warning that closing the page forfeits queue position. Keep the Kaggle page open while queued, as the owner plans to do. The [10:21 UTC check](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49515042247/job/152447929542) still showed QUEUED after closure. That status cannot confirm queue position.

At the owner's request, Codex [restarted the submission workflow](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49511551947/job/152448214565). The submission step was in progress at last check. Kaggle acceptance of a new version and the GPU result remain unconfirmed. Use the status-only workflow for follow-up and avoid another submission. The owner prefers brief updates and minimal token use.

### Terminal Kaggle result (15 December 2026)

Verified at 13:09 UTC: the latest [status-only job 152478413399](https://github.com/deletedfrog-hash/Political-Punch-Up/actions/runs/49515042247/job/152478413399) reported `KernelWorkerStatus.CANCEL_ACKNOWLEDGED` at 11:09:41 UTC. The verification step failed, artifact upload was skipped, and the run has no artifacts. GPU execution, GPU name and output retrieval are unverified. No further submission or rerun was made. Next step: investigate the cancellation in Kaggle notebook history and obtain owner approval before any new submission; the planned Blender/Godot pipeline was put on hold at that time and has since been superseded by the UPBGE decision. Stop the monitor after reporting this terminal cancellation.
