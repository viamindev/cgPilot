# Checking changes

## Context budget

Run `python -m pip install tiktoken==0.14.0` and `python -B tests/context_budget.py` in a development environment. Windows CI runs this separately. The first run downloads the o200k_base vocabulary. Production helpers need no tokenizer.

Count the entry file including metadata (limit 390 tokens) plus one focused guide response. Each lookup must save at least 30% against v0.4.0 reading the entry file and both full references. This compares instruction text only. Follow-up reads, agent prompts, tools and media cost extra. Inspect coverage before accepting shorter instructions.

## Windows release asset

From a clean checkout run `python plugins/windows.py cgpilot.pyz` with a fresh output path. Update the version and printed SHA-256 in both READMEs and docs/install.md before testing. Attach the exact tested file as `cgpilot.pyz` to that GitHub release. Compare the downloaded digest before announcing it. Keep the binary out of Git.

The quick-start tests substitute a local URL for the release URL and use temporary profiles. Windows runs the command through PowerShell. Other systems check its Python payload. The tests cover valid and tampered downloads, reinstallation and conflicting edits. They do not check GitHub availability.

## Automated tests

From the repository root, use Python 3.11+ with PyYAML in a development environment. The helper scripts themselves use the standard library. Install FFmpeg with libx264 and ffprobe to include the MP4 test. CI runs that test on Windows and Linux.

```sh
python3 -m pip install PyYAML
python3 -B -m unittest discover -s tests -v
```

Follow the [installation instructions](../docs/install.md) with one fresh checkout linked to both clients. Start new sessions outside the checkout. Check that each client lists its skill and all four [roles](../docs/install.md#roles) exactly once. Test the one-session Claude plugin separately without personal links. Codex CLI 0.177.4 skips linked skills when the checkout contains `.claude-plugin/plugin.json`. Claude Code can load this directory directly. These checks cover discovery only.

The tests use temporary files, synthetic frames and simulated network responses. Project tests cover initialization, expanding a project without overwriting files, moving the root, using scene-relative links and keeping one shared review version. Native extensions in these tests are fixtures. They do not prove that the corresponding application is installed. They exercise metadata, local links, glTF dependencies, interrupted downloads, file integrity, versioned reviews and video encoding. Journal tests use an in-memory GitHub substitute and two temporary device folders to check opt-in, private destinations, concurrent edits and exclusions. They need no GitHub credentials. Live Blender saves, real asset availability and artistic quality need separate checks.

Stage tests cover stage order, Lookdev and Rig opening together, skipped stages, the fixed evidence list, refused gates without evidence, a reference decision, reviewer decisions or a Gatekeeper PASS, frame sheets for every video, refused media copied unchanged into a recheck or after a reopen, artist-only waivers and approvals, escalation after two rounds for new projects and stale propagation on reopen. They also cover the look gate: a lit frame from Layout on, named zones, scores of at least 7/10 or an artist waiver, blank or undersized captures and rounds planned before these rules. The manifest test uses stand-in Blender objects. Run `manifest.py` inside Blender before relying on it.

Repository tests compare every Codex and Claude Code role, check that the Codex plugin copy and pinned install tags match the skill version, validate `behavior.yaml` and check that every relative link and heading anchor resolves.

Layout tests cover shared and per-shot destinations, exact IDs, missing folders, relocation and one version sequence. The MP4 test keeps the header and size while corrupting the frame data. File presence passes, decoding fails. Playback needs a separate review.

## Blender → EffectCraft

Outside CI, render one small asymmetric frame with color patches and transparency. Import it at native size, save, reopen, export RGBA and compare decoded pixels.

Verified on macOS with Blender 5.3.1 (Cycles CPU, Standard) → EffectCraft CLI 0.26.0 (software). One 64 × 36 PNG RGBA8 matched in all 2,304 pixels, including transparent and opaque areas. Partial alpha, EXR passes and sequences remain unverified.

## Render quality

The offline suite checks cross-renderer comparison using synthetic native settings. Run the separate Cycles integration checks with Blender on the path from the repository root. Start a fresh background session without a project.

```sh
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P tests/blender_render_profile.py
```

These checks use disposable scenes in memory. They cover identical quality from different inputs, repeat application, resource limits, protected shot settings and rejection of locked shots and other engines. They never render or save. An actual production image, render cost and compatibility with other hosts require separate evidence.

## Deformation

Run `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tests/blender_self_contact.py` from the repository root. Disposable meshes exercise a skinned fold between keys, adjacent faces, cross-object world transforms, subframes and restoration of the original time. Stage tests cover the independent review of weight, inertia and intersections.

## Behavior checks

The offline [motion tests](test_motion_check.py) check the numbers. [behavior.yaml](behavior.yaml) checks how the lead acts: each entry gives a prompt or setup and the expected behavior, including the stage gates.

Use a fresh chat for each entry. For a change to the instructions, compare the same prompt and inputs against a previous revision or a session without the skill. Keep model, permissions and tool access consistent. Review tool history for side effects and have an artist judge whether the advice helps.

For changes to the save helper, use a disposable Blender project. Check the active file, rotating backup, external modification handling and restoration of the previous save preference. Never use a client's working file as a test fixture.
