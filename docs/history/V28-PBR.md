# MOIRAI 2.8 — PBR engineering preview

**Not a completed photorealistic release.** The Three.js path is implemented in source but could not be executed in the build environment because dependency downloads failed. The prior functional renderer remains as fallback. Native QNX execution requires the existing VM and executable. This package does not change either.

## Preview installation (Windows)
1. Back up `C:\moirai\web` outside the project and stop the dashboard (Ctrl+C). Extract this ZIP directly into `C:\moirai`, preserving folder structure; only `web`, a new script, and documentation are included.
2. Run `C:\moirai\scripts\install-pbr.cmd` once with internet access. It downloads the pinned MIT-licensed Three.js r160 classic build from the upstream GitHub repository, validates basic file properties and prepends it to app.js, retaining a backup. This is not a cryptographic integrity check. The dashboard itself does not need internet afterward. No npm, QNX rebuild or SSH changes are required.
3. Start the existing dashboard and hard refresh. In Chrome DevTools Console, run `document.querySelector('#cell3d').dataset.renderer` — `three-pbr` indicates the Three.js initialization path; `webgl` or `software-mesh` indicates fallback. Visually inspect the result; the PBR path has not been verified here.
4. Compile, run, inspect the trace, scrub back and forward, change the scenario, try the 2D toggle, and run research atlas/benchmark. Verify that status reports QNX connected before claiming native evidence. No run results are prefilled.
5. Roll back by restoring the backed-up web directory and restarting the dashboard.

## Graphics implementation
Three.js MeshPhysicalMaterial for transmission, IOR, clearcoat, iridescence, metallic roughness and environmental lighting; PMREM reflections from a procedural studio environment; shadow-casting directional lights; 2048x2048 procedural marble, brushed-metal and wafer textures; detailed bevelled machine meshes, fasteners, vents, jointed arm, dynamic wafer state, architectural columns and arches. The Discover backdrop and portraits still use separate illustrative reference artwork; the industrial cell is a simulated 3D model, not physical equipment. Rendered motion interpolates recorded events and does not measure physical positions. The sphere uses PBR by default if initialized and retains the illustration toggle. Legacy controls and API routes are unchanged.

The supplied reference is a generated design concept. Exact photorealistic equivalence, performance on your hardware, and native QNX regression have not been verified. This is a preview intended for reversible testing, not a submission-ready claim.

Three.js upstream: https://github.com/mrdoob/three.js/tree/r160 (MIT). The installer fetches the upstream release including its license notice. Full MIT text in THIRD_PARTY_LICENSES.txt.

## Checks completed in this build environment
- JavaScript syntax check passed (`node --check`).
- Chromium browser regression through a local test transport to the real POSIX C++ engine passed: balanced compilation, sphere navigation, run, both wafer captures, rewind, 63-scenario atlas and 3,000-case benchmark, no uncaught JavaScript exceptions.
- Renderer during this test was `software-mesh`, **not** `three-pbr`.
- The native QNX, PBR, installer-on-Windows and visual-match acceptance checks are open.
