# Wild Wonders · Visual Bible
**Version 1.0 | Original design direction | English-first | 27 December 2026**

## 1. North star: a living world, not a collection of pages

A welcoming, sculpted adventure world inspired by fictional temperate highlands. Explore → discover → create → share → challenge, with player choice rather than enforced quizzes. Make the world readable at a third-person camera distance: hero landmarks and safe paths first, medium-scale features second, small decorative detail last. A player can walk around, behind and through appropriate objects. Do not create another existing game's assets, copy a reference game interface, use concept art as a flat world backdrop, or use a cinematic render to claim that a scene is playable.

**Priority order:** responsiveness, readability, actual interaction, visual coherence, then scene density. A small, beautifully finished scene beats six empty maps. V0.1 is Home Valley + BUDDY + the complete Lost Buddy mission. Use the active game's engine and assets if approved and compatible; do not initiate an engine rewrite.

## 2. Visual language and continuity

| Role | Direction | Suggested sRGB |
|---|---|---|
| Universal vegetation | deep moss / fern / sunlit leaf | #345A45 / #5D854E / #B5C66B |
| Timber | amber grain, rounded edges | #946742 / #C59A62 |
| Stone | warm grey, lichen | #7C8277 / #A6A18B |
| Water | cyan turquoise with darker depth | #207E88 / #69BCCA |
| Sky / distance | blue haze, warm soft clouds | #7EADD1 / #F0DAAF |
| Build / robot identity | muted teal, porcelain, amber | #658981 / #E6D8C6 / #FFBD61 |
| Visor / joints | charcoal warm black | #292D30 / #4C4E4C |

Palette is a starting point, not an image-sampled colour matching guarantee. Use bevels, controlled roughness/specular, chunky soft silhouettes and hand-painted variation. Avoid uniform glossy plastic, ultra-noisy photo textures, overly saturated emissives and black shadows. Use a single original leaf/loop motif where suitable; no borrowed brands, IP or real cultural symbols. Hero assets get shape and detail; backgrounds get clean silhouettes. Clothing can vary by biome without altering player identity. Keep geological continuity: valley stream → higher alpine headwaters → forest tributary → lake. Fictional geography; not a real map.

### World graph (suggested, engines may stream via portals)
- Home Valley ↔ Snowy Peaks via marked mountain path; Home Valley ↔ Creature Forest via woodland footbridge.
- Creature Forest ↔ Mystery Ruins via stone arch; Home Valley ↔ Inventor's Lab via workshop path.
- Inventor's Lab ↔ Family Camp via river trail; Mystery Ruins ↔ Family Camp via lakeshore descent.
- Use clear signposts, visual landmarks, short safe routes and persistent mission/inventory state. A portal is acceptable for performance if the place is fully 3D on entry and the player retains state. No forced map completion.

## 3. Six environment design sheets

Every region has the same gameplay units, camera controls, scale and save/inventory rules. The given dimensions are **starting design targets** (not surveyed measurements); tune to real runtime playability. Core paths should be generous at 2–3 m width; no invisible barriers without a visible reason. Use accessible reset points beside water/cliffs, friendly warning feedback, no punitive fail loop.

### 01 · Home Valley — [concept](concepts/01_home_valley.png)
**Mood:** warm golden late-afternoon sun; welcoming first view from grassy trail. Camera framing: treehouse left, workshop near centre-left, stream and arched bridge centre-right, waterfalls and alpine skyline in distance. **First build:** ~100 x 100 m active loop, with distant mountain mesh or sky extension. Actual navigable trail, curved streambank, wood cabin exterior/porch, garden, bridge construction pad, short route to BUDDY. Hero: tree with ladder/treehouse silhouette (interior optional), cabin, assembled bridge, waterfall. Modular: grass, wildflowers, boulders, pine trees, fence, bridge plank/rail, chest/crystal.
**Interactions:** approach workshop → collect three resource items → preview and assemble bridge with snap points (requires owned materials) → cross → find BUDDY → activate → return to base → save. A collision-backed bridge becomes passable only after build event. Water is animated via scrolling normal/flow shader with foam ribbons; volumes handle safe reset or shallow wading. Workshop door optional: do not show fake openability. BUDDY must actually follow player and complete the mission, not move as scenery.
**Acceptance view:** from starting trail looking toward bridge and waterfalls; from built bridge looking back at workshop; BUDDY returning in motion. Make bridge path visibly legible.

### 02 · Snowy Peaks — [concept](concepts/02_snowy_peaks.png)
**Mood:** snow blue shadows, warm golden sunrise, teal crystal accents. Hero silhouettes: distinct ice cave entrance, safely fenced lookout shelter, snow bridge and distant peaks; snow-covered pines, rock faces, wind drift. ~80 x 100 m circuit of widening trail and lookout. Use terrain layers (rock/snow/blended), snow caps on rocks, slow sparse snow particles. Avoid white-on-white route markers: teal signs and dark wood.
**Interactions:** find a trail marker, choose an appropriate route, collect an energy sample in cave, use lookout to reveal a landmark. Optional later drone route based on coordinate navigation. Walk/turn surfaces maintain friction; no deceptive unmarked steep drops. BUDDY shares the same canonical silhouette with removable snow accessories only.
**Acceptance view:** snow trail toward lookout + cave entrance; enter cave and exit; stable collision and visual contrast in both lighting conditions.

### 03 · Creature Forest — [concept](concepts/03_creature_forest.png)
**Mood:** layered forest canopy, dappled sunlight, amber firefly specks and moss-green floor. Use three reusable tree variants with modular trunks and branches; avoid completely hiding camera behind foliage (fade nearby vegetation). Hero: hollow log habitat, stream crossing, forest canopy viewpoint. ~80 x 80 m clear loop, short spur to quiet habitat clearing. Creature silhouettes: original moss-backed rabbit-like animal, seedling creature, low rounded water creature; simple idle, notice, walk, rest. None are real species identification or ecology claims.
**Interactions:** quietly observe, discover habitat clue, place safe food or water station as a game mechanic, unlock creature journal; gentle creature reactions (approach when still, retreat if player rushes); never capture or harm unwilling animals. No unavoidable combat. Avoid real feeding guidance; clearly fictional.
**Acceptance view:** foliage with unobstructed player, one creature behaving over time, readable footbridge and discovery journal.

### 04 · Inventor's Lab — [concept](concepts/04_inventors_lab.png)
**Mood:** warm wood + brushed brass + muted teal equipment; broad glass windows and greenery. Hero: repair bench, modular robot station, greenhouse planter, drone docking ring. Start with ~20 x 20 m accessible open workshop; outdoor extension later. Sturdy rounded machinery, gear props as stationary visual cues; cables and tubing have orderly routes, no clutter over walkable paths. All stations have visible affordances.
**Interactions:** pick component, place in snapped slot, repair BUDDY, execute deterministic command (move, turn, stop, water simulated planter) with visible outcome. Visual block coding and live AI are later interfaces: first version may implement explicit inputs and fixed rules only. No untrusted code execution or direct hardware control. Technical claims clearly illustrative.
**Acceptance view:** BUDDY at bench, player walks around station, game state changes after valid component placement, cancelled action is recoverable.

### 05 · Mystery Ruins — [concept](concepts/05_mystery_ruins.png)
**Mood:** warm sandstone, cool teal pools, moss and amber/teal/lime geometric glow. Fictional original architecture without specific real-world religious, heritage or proprietary game symbols. Hero: circular mechanism with triangle/cube/other clearly distinct geometry, walkway, stone arch, shallow water. ~50 x 60 m puzzle court. Use restrained emissive pulses, non-colour redundant shape cues and shape symbols. Puzzles are visible in the world, not compulsory worksheets.
**Interactions:** rotate, align or arrange shapes, investigate sequence, open gate after a valid configuration, reset or ask BUDDY for a clue. Wrong attempts yield hints, not loss of progress. Use declared explicit solved states; no random lockout. Design puzzles that genuinely test geometry and patterns.
**Acceptance view:** puzzle at approach distance and close-up of visual response; prove unsolved → solved → unlocked passage in runtime, with reset and colour-independent reading.

### 06 · Family Camp — [concept](concepts/06_family_camp.png)
**Mood:** lakeshore sunset, cedar cabins, dusk teal, warm lanterns and campfire particles. Hero: shared planning table with world map, garden, dock, cooperative challenge circuit. ~65 x 70 m quiet accessible camp. Fire is stylized ambient only, no risky real-world instructions; dock edge is protected with reset volumes.
**Interactions:** place shared decorative object, select cooperative objective or practice alone with NPC BUDDY, use preset emotes/short phrases when approved multiplayer exists. First offline build is ordinary single-player camp, not simulated real people or fake accounts. When networked later, parent-approved invite-only rooms with explicit join; no public chat, private messaging, microphone, advertising, purchases, or disclosure of real child details. No claim of live multiplayer until two independent clients have been actually tested.
**Acceptance view:** panoramic lakeshore, group activity station, two-way navigation and solo cooperative-practice state. Multiplayer verified separately when authorized.

## 4. Character design: BUDDY (canonical, one model)
**Use [07_buddy_model_sheet.png](concepts/07_buddy_model_sheet.png), not the variable robot cameos in environment images.** The sheet is a concept turnaround, not calibrated orthographic geometry. Resolve small visual inconsistencies by prioritising front and three-quarter view; no separate alternate characters. BUDDY is a tiny original exploration partner: beige porcelain egg-like oval body, dark curved face visor, amber animated eyes, single flexible amber antenna, muted teal belly and foot accents, short articulated arms with mitten grippers, two rounded feet. Approximate 0.65 m tall including antenna; body 0.43 m wide (target), compared with configurable stylised player ~1.4–1.65 m. Head/body is one shell, face direction established by visor; allow a small body lean or head/visor tilt if the rig supports it. Arms and feet attach to clearly defined joints. Keep shape consistent while adding region-specific non-permanent clothing/props. Player/avatar concept figures are illustrative only; provide player-controlled appearance options and no inference about real children.

### Asset and rig
- Build a clean exterior shell with bevels, visor, belly panel, back access plate, antenna, arm and leg components. Articulated parts and non-interpenetrating neutral pose; root at ground contact. Use original model (procedural rounded geometry permitted) then convert to optimized GLB; no third-party IP meshes.
- Suggested rig: root, body, antenna segments, shoulder/elbow/wrist L/R, hip/knee/ankle L/R. Face via small emissive eye sprites/material or morph targets. Avoid flashing, no extreme bloom. Use a capsule collision separate from visible geometry. Joint travel limited to believable distances.
- Mesh target LOD0 8–15k triangles, LOD1 4–7k, LOD2 1–3k; texture atlas 1024–2048 px maximum; at most 3–5 materials. These are design budgets, benchmark and adjust. Keep source .blend when available; export meters, name assets and record transforms.

| Animation clip | Requirement / target |
|---|---|
| idle | gentle antenna sway, slow blink, 2–4 s loop |
| walk | short lively steps, 0.7–1.0 s cycle; speed match |
| jog | bouncy short stride; smooth walk/jog transition |
| turn | 45–90° look/turn, no spin snapping |
| wave | 1–2 s greeting |
| curious | lean/tilt, amber round eyes, no strobing |
| worried | softened eye curve, brief child-friendly hint |
| reach / collect | grip pose, item visibly attaches to hand or snaps to inventory on event |
| celebrate | small hop and cheerful eyes at mission success |
| wait / return | calm idle or navigate back to waypoint |

Use animation blending (0.12–0.25 s suggested); procedural animation fallback only if clear and actually tested. Expressions map to semantic events: happy, curious, worried, resting. No constant bouncing. BUDDY is support, not an emotionally manipulative companion: no guilt messages for absence. Deterministic follow state machine: IDLE → FOLLOW → INTERACT/WAIT → RECOVER. Follow at ~1.5–2.5 m offset, avoid world obstacles using navmesh/waypoints or local steering; stop near player. If blocked, replan; after a bounded timeout, visibly rematerialise at a valid safe checkpoint, never inside a wall or water. Ensure save/load, bridge changes and reset work. No cloud AI dependency or claims of actual intelligence in V0.1.

## 5. Real-time art pipeline (Babylon.js preferred; adapt the running engine)
1. **Preflight:** record engine, version, installed tools (Blender availability), GPU and actual device testing capability. Do not install system apps, change driver/network or enable paid services without approval. Reuse a legal compatible asset pack; check exact source, version and licence. Keep a reference art directory separate from in-game textures. This pack includes no third-party runtime asset downloads.
2. **Blockout:** terrain heightfield/mesh, walkable loop, spawn, reachable landmarks, safe reset and collision geometry. Give camera line of sight. Lock gameplay before adding detail. Separate visual terrain, physical collision and navmesh/waypoints.
3. **Model:** build modular terrain props, rocks, trees, structures and hero items. Metric scale (1 unit = 1 metre), GLB/glTF, consistent origin at ground for props, apply transforms, correct normals, UVs, LODs. Asset IDs lower_snake_case: e.g. hv_bridge_segment_01, veg_pine_01, buddy_v1_lod0. Keep shader setting names stable.
4. **Material & environment:** PBR baseColor (sRGB), roughness, metallic, normal maps / AO as appropriate. Keep practical 1–2k atlases; 512–1k small props. Use tiled terrain blends rather than 4K unique textures per rock. Minimise material slots and texture duplication. Prefer local bundling/cache of authorised assets; no fragile third-party hotlinks at runtime.
5. **Animation:** use labelled clips on rig; validate idle, locomotion, jump/land, reach and companion follow. Player controls: camera orbit, zoom within safe bounds, walk/sprint, jump, interact. Smooth transitions with acceleration/deceleration. Animation events drive pickup, placement, door opening; physics remains authoritative. Never animate avatar straight through solids.
6. **Light:** sun as directional key, hemisphere or environment fill; contact shadows near characters, cascaded or bounded shadow map as supported, soft ambient occlusion if affordable. Warm key/cool ambient contrast. Avoid crushed blacks; check interior/forest readability. Simulate volumetric atmosphere with height/distance fog if full volumetrics expensive. Add restrained postprocessing (tone mapping, AA, optional mild bloom), no motion blur by default. Adjustable brightness and reduced-motion option.
7. **Water & foliage:** animated water normal/flow + depth colour, shoreline foam strip and low-cost waterfall mesh/particles. Reflection optional and quality-scaled; stop if expensive. GPU instances or thin instances for dense rocks, trees and grass; near-field grass wind in shader or simple animated clumps. Hide unnecessary geometry beyond distance. Texture alpha cutout preferred for foliage; cap transparent particles. Avoid repeated giant UV-stretched textures.
8. **Validate:** actual playable render at consistent camera poses. For each region record screenshot pair (concept vs real runtime) clearly labelled, 20-second uncut gameplay recording when feasible, actual traversal test, runtime performance and known gap. Check day/night readability if implemented; do not mislabel offline Blender renders as game. Code and images can be shared publicly, but keep private savegames, logs, family account data and personal screenshots local.
9. **Freeze:** save rollback-ready version and asset hashes. Update register for each asset with licence/source/parent asset, LODs, animation clips, size, integration status and test result. If blocked, report exact issue and preserve original playable build.

### Scheduling priority (do not alter current active task)
- P0: player + BUDDY + 3D Home Valley terrain/cabin/bridge/river, real animation and complete mission.
- P1: high-quality foliage, material palette, environmental light, return/checkpoint and benchmark. Improve vertical slice before opening new regions.
- P2: Snowy Peaks, Creature Forest; then Inventor's Lab, Mystery Ruins, Family Camp through existing mission checkpoints. Do not start duplicate development. No promise of fixed 3-day completion.
- P3: family multiplayer, visual programming, audio with original or licensed sounds and separate authorised integration. Keep public chat off.

## 6. Performance and quality target — not measured results
Primary target: 1920x1080 on the actual development PC; aim 60 FPS where practical, minimum target 30 FPS sustained for High profile in the representative playable loop. Do not assert GPU capability based solely on its model. Provide device, browser, resolution, engine, quality mode, duration, median and 95th-percentile frame time, visible draw calls/triangles and peak GPU memory where measurable. Test for 60 s with a reproducible path including camera turn, bridge, water and companion. Avoid CPU-only or headless screenshot claiming GPU runtime. Frame time reference: 16.7 ms = 60 FPS, 33.3 ms = 30 FPS.

| Setting | Low | Medium | High |
|---|---|---|---|
| render scale (starting) | 0.65–0.8 | 0.85–1.0 | 1.0 |
| shadow map size | 512–1024 | 1024 | 2048 (only if profiled) |
| grass/props | sparse, short distance | medium | dense near route |
| water | basic animated | foam/depth | optional inexpensive reflections |
| effects | off/minimal | restrained bloom | restrained bloom/AO if measured |
| LOD/culling | aggressive | balanced | near silhouettes detailed |

Suggested starting visible budget: 100–200 draw calls and 100k–300k visible triangles in first playable scene; substantially tune based on actual measurements, engine and device. Avoid GPU-intensive mirrors, per-leaf physics and per-object shadow passes. If performance misses, profile first; reduce foliage density / shadow distance / reflection and resolution before sacrificing core character animations or collisions. Restore player-visible quality where instrumentation proves headroom. Preserve a fallback render profile on low-performance devices. Provide graceful context-loss/reload route.

## 7. Interface, interaction and child-facing experience
Default English everywhere (object labels, prompts, tutorials, map, errors, settings). Minimal in-world quest hint: e.g., "Find BUDDY", "Collect wood", "Build bridge", "Back to camp." Prompt appears near actionable object; visual and optional audio feedback confirms. WASD/arrows, mouse camera, Space jump, E interact as suggested; show actual supported controls. Touch/controller only if implemented and checked; distinguish NOT TESTED. Reduce motion, prevent camera clipping and sudden cuts, offer pause, clear volume, graphics and fullscreen controls. No advertising, loot boxes, pressure streaks, public player discovery or personal-data entry. Future shared rooms require parent-managed auth, revocable invites and privacy controls.

## 8. Acceptance gates (evidence, not a self-reported score)
- **Reference fidelity:** original coherent silhouettes, mood, palette and three-dimensional spatial hierarchy; identify at least three scene-specific landmarks recognizable from reference. Note any substitutions.
- **Actual 3D:** screenshots plus traversal/rotation show parallax, actual geometry/occlusion, real interaction, not a textured background. Walk up to and around three landmark props. Background skybox is acceptable only for distant horizon.
- **Playable V0.1:** new save → movement/jump/collision → gather → build and cross bridge → BUDDY found and follows safely → return → save/reload. Record action sequence and failures; test collision with land, bridge and water reset.
- **Animation:** player idle/walk/run/jump/land; BUDDY idle/walk/wave or reach, emotions, blocked-path recovery. Show actual transitions in runtime; mark absent clips.
- **Performance:** benchmark according to section 6. Record actual evidence, do not invent 1080p or FPS; fall back where necessary.
- **Quality review:** at least three labelled runtime screenshots per completed region (hero view, interaction close-up, traversal view), same version/commit and quality setting. No placeholder blocks in foreground when calling art pass complete. Concept frames are not acceptance screenshots.
- **Licensing and safety:** no unauthorised third-party or private data in shared repository; asset register complete and runtime data local. Multiplayer/AI verified separately or NOT IMPLEMENTED.
- **Status categories:** DESIGN_COMPLETE, RUNTIME_NOT_STARTED, BLOCKED, PARTIAL, TESTED_PASS. This art archive is DESIGN_COMPLETE only, runtime NOT_STARTED/UNVERIFIED. Game developer runs tests and ChatGPT/owner performs separate acceptance.

## 9. Reference resources (optional after permission)
- Blender glTF exporter: https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html
- Babylon.js documentation: https://doc.babylonjs.com/
- Babylon.js glTF importer: https://github.com/BabylonJS/Documentation/blob/master/content/features/featuresDeepDive/importers/glTF.md
- Poly Haven license: https://polyhaven.com/license
- Quaternius license and per-kit terms: https://quaternius.com/license and https://quaternius.com/faq
- Colyseus later: https://docs.colyseus.io/
- Blockly later: https://docs.blockly.com/

## CRP / project index
Core knowledge: composition and original reference art are distinct from 3D geometry, rigging, runtime rendering and game-state evidence. Idea: reusable scene modules and canon companion. Wish: children explore and eventually create an original world. Decision: one consistent world, Home Valley quality before expansion; art archive separate from running implementation. Unknowns: actual engine, host readiness, frame rates, existing assets, BUDDY runtime implementation and multiplayer. Next: safe checkpoint integration on the active project's authorised branch, actual screenshots and independent review. Tags: Living Earth; Wild Wonders; Eco Adventure; LIVING-EARTH-ART-001; BUDDY; visual bible; GLB/glTF; 3D art pipeline; child-safe play.
