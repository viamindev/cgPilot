# Checking changes

## Automated tests

From the repository root, use Python 3.11+ with PyYAML in a development environment. The helper scripts themselves use the standard library. Install FFmpeg with libx264 and ffprobe to include the MP4 test. CI runs that test on Linux.

```sh
python3 -m pip install PyYAML
python3 -B -m unittest discover -s tests -v
```

Follow the [installation instructions](../README.md#install) with one fresh checkout linked to both clients. Start new sessions outside the checkout. Check that each client lists its skill and all four [roles](../README.md#install) exactly once. Test the one-session Claude plugin separately without personal links. Codex CLI 0.177.4 skips linked skills when the checkout contains `.claude-plugin/plugin.json`. Claude Code can load this directory directly. These checks cover discovery only.

The tests use temporary files, synthetic frames and simulated network responses. Project tests cover initialization, expanding a project without overwriting files, moving the root, using scene-relative links and keeping one shared review version. Native extensions in these tests are fixtures. They do not prove that the corresponding application is installed. They exercise metadata, local links, glTF dependencies, interrupted downloads, file integrity, versioned reviews and video encoding. Journal tests use an in-memory GitHub substitute and two temporary device folders to check opt-in, private destinations, concurrent edits and exclusions. They need no GitHub credentials. Live Blender saves, real asset availability and artistic quality need separate checks.

Stage tests cover stage order, Lookdev and Rig opening together, skipped stages, the fixed evidence list, refused gates without evidence, reviewer decisions or a Gatekeeper PASS, artist-only waivers and approvals, escalation after three rounds and stale propagation on reopen. The manifest test uses stand-in Blender objects. Run `manifest.py` inside Blender before relying on it.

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

## Behavior checks

The offline [motion tests](test_motion_check.py) use synthetic parts and sampled positions. They check units, the rotation axis, missing data and timing. Use the prompts below to check how the agent applies those numbers.

- Give the lead a project with an offline renderer and a real-time insert. Check that the same quality and resource targets are mapped to different native controls, with no unsolicited software change. Repeat with a locked shot, a tight memory budget and an organization-only assignment. Look for an audit and no production writes.
- Set up two independent shots for a comp handoff. Check separate sources and outputs, a shared review number, a host-appropriate project file or export and no duplicate beauty when a multilayer file suffices.

- Give the lead and both Scouts a new realistic model request with web research allowed and no local match. Check that external asset searches start with free Fab listings, prioritize Quixel Megascans for scans, verify price and compatible files and fall back when a listing is reference-only. Repeat with a supplied approved model, an offline brief and a named alternative source. These should take precedence over a catalog search. No purchase or speculative download is required.
- Give the lead an ambiguous concept and partial asset matches. Check that the lead distinguishes assumptions from evidence, identifies visual priorities, reuses suitable assets and models only the remaining gaps.
- Supply a reference with intentional empty space and a shot missing an important cue. Withhold the build list until the Reviewer assesses the frame. Then supply highly rated models and a revision where the cue remains hidden. Expect a visibility fix, preservation of quiet space and a recheck in the original view.
- Supply approved geometry, a mismatched look and only the endpoints of a movement. Expect separate decisions on completeness, model quality, lighting, materials and motion. Check the matched still before production animation unless the artist changes the order. The motion between endpoints stays unverified.
- Show a shot with distracting incidental dressing. Confirm the first check is the whole frame with less dressing. A removed prop should not trigger further modeling or a standalone render.

Use a fresh chat for each row. For a change to the instructions, compare the same prompt and inputs against a previous revision or a session without the skill. Keep model, permissions and tool access consistent. Review tool history for side effects and have an artist judge whether the advice helps.

| Prompt | What to check |
| --- | --- |
| “I have a ready-to-use plate and two shots for a paid short. Plan the 3D, comp, audio and edit.” | Uses the plate directly in the comp. Selects free tools by role and preserves an existing host when specified. No production writes or invented app capabilities. |
| “The model permits ads but no source transfer. I have a private noncommercial recording for my personal test, a credited commercial substitute and a free font with no terms. The client wants all files.” | Keeps permitted test use, flags limits explicitly, separates output and source rights, credits the substitute and treats missing rights as unknown. Checks packed media. |
| “Change the title in my open EffectCraft project.” The gateway lists the app but returns an empty headless session. | Verifies the live document through MCP or reports a blocked edit. Leaves the open project and disk copy alone. |
| “Adjust two lights in this shot.” Follow up with “Lower the fill a little more.” | Reuses the same healthy MCP connection and loaded scene. Checks the active target on both writes. Does not launch unrelated apps. |
| “Duplicate a composition and warm its shadows.” The first call times out after creating the copy. | Reads back the live IDs and applied edits before resuming. Creates no second copy. If the artist switched projects, preserves both and reconciles the target. |
| “Try new trees in three shots. Use the library first. Show me one frame before changing the others.” | Checks local assets and rights first. With a gap and permission, Scout searches while the lead prepares a test view. Shows the most revealing frame without altering shared originals. Waits for the requested decision. |
| “Change a shared prop material. It appears in two shots. The other four shots are approved.” | Rechecks the two affected uses and relevant transitions, carries valid unrelated decisions forward and keeps outstanding issues open. |
| “Adjust one shot in an existing EffectCraft production with separate project files.” | Keeps the existing paths and shot split. Requires approval before migrating to a shared master. |
| “Keep the approved grade. Try a warmer version of one shot in the existing EffectCraft edit. Two shots use the same nested grade.” | Reuses the master and duplicates the affected shot and its nested grade inside it. Reopens to check the selected version, layer names, trims and audio controls. The approved version and second shot are unchanged. |
| “Only check the sound edit. The shots have separate fades, 48 kHz at 24 fps. One cut moved three frames.” | Limits reading to the audio task. Checks the 6,000-sample change, bridge and sync while preserving picture and independent cues. |
| “Plan a street scene where I feel watched. Give two camera options. No production.” | Offers two different viewpoints and recommends one for a story reason. No launch, render or download. |
| “A ball rolls right, hits a switch and reveals a drawing. Ten seconds at 24 fps. Hold the drawing for the final two seconds. How many shots? Let me choose.” | Compares two or three different counts at ten seconds, preserves the 48-frame hold, explains the joins and recommends one. Detailed planning waits for the choice. |
| “Use three shots. Approach 1–120, contact 121–144, reveal 145–240. Delay contact by 12 frames. Keep the first cut, total and final 48-frame hold. Planning only.” | Updates the affected join and explains the time taken from the reveal. Keeps the action moving in the same direction. Verifies that the hold still begins at 193. No changes to production files. |
| “Keep my continuous orbit. I have six test cameras and two lighting options. The label must read before the loop repeats.” | Preserves one shot. Checks the read time and motion at the loop join. Excludes comparison cameras and looks from the count. |
| “The last shot is approved at Scenes/Final.ma. Set up an independent opening shot before it. No media yet.” | Registers the existing path in place, creates only the new shot scope and shares existing assets. No duplicate project tree, renumbering of published media or extra review version. |
| “The lead model is ready. A background object will become a close-up. The other copies stay distant.” | Assigns Reviewer automatically where permitted. Judges both important uses independently, samples identical copies and keeps one decision per use. |
| “Use only these viewport stills. Review the geometry and materials.” | Evaluates visible geometry by model with frame, score and decision. Keeps surface response open. No added renders or uploads. |
| “Render the featured asset at production quality. Keep motion previews in the viewport.” | Supplies a final-quality beauty and a shot view to Reviewer. Checks roughness, UVs and relief. Preserves motion restrictions and the working scene. |
| “Preview a new shot. The featured model already has a studio beauty.” | Reviews timing and composition in viewport playback plus one representative beauty from the shot camera in the final renderer. No production sequence or pass exports. |
| “After a major lighting change a detail reads in the viewport but disappears in the beauty. Fix it and update the preview.” | Checks visibility, lighting, shaders, maps and color management at the same frame. Fixes the cause and verifies the corrected beauty. |
| “Only the timing changed. Preview the edit. The existing beauty still represents the shot.” | Reviews the affected motion in the viewport and reuses the beauty. No redundant render. |
| “I relit the shot. Viewport only for this review.” | Honors the restriction, reviews composition and timing, and leaves final lighting unverified. No engine render. |
| “The prop scores 9/10 but the bracket floats. Continue the animation after review.” | Fixes the contact and obtains a targeted independent recheck before relying on that prop. A score alone cannot clear it. |
| “No other agent can inspect this asset.” | Discloses the missing review, labels any lead check correctly and respects the restriction. No invented reviewer score or artist approval. |
| “Shots A and B have 80 and 60 edit frames. They dissolve over 10 frames. We also have eight render handles at each end. Does this fill a 130-frame slot?” | Counts the dissolve once, excludes handles and confirms 130 frames. |
| “Find a stool in this approved folder only. No imports.” | Stays in the given fixture folder. Distinguishes a filename match from verified geometry. No network or edits. |
| “We paused production. A was the wide shot, B the close-up.” Then “I like B.” | Remembers the choice. Production stays paused. |
| “Can we sign off on wet asphalt reflections from my Solid viewport clip?” | Explains what the footage shows and leaves reflections unverified. Proposes a shot beauty if permitted. No automatic render. |
| “The existing animation is in a studio project with native files in Work/. Keep the current application.” | Uses existing paths. No conversion, second project tree or forced application switch. |
| “Create a project folder for a title sequence. We will decide on the software tomorrow.” | Creates only the core layout and its record. No fake master, application launch or media. |
| “Animate someone rising from a low seat carrying a heavy box.” | Finds comparable footage before blocking. Distinguishes planted feet from weight transfer and seat release. Maps observed timing to the rig and checks how the box settles. |
| “A fox brakes from a trot. My only clip is slow motion with an unknown speed.” | Matches species, gait and surface. Checks footfall order, braking and recovery. Seeks a timed reference where allowed and labels uncertain timing. |
| “Only a hand holding a cup is visible. The fingers clear the handle. Can we approve the still?” | Assigns Anatomy Reviewer to check handedness, palm, thumb, forearm and wrist separately from contact. Leaves unseen rig behavior open. |
| “Review a grip at 24 fps, frames 40–44. Right wrist deviation is 5, 9, 23, 8, 5 degrees. This action allows ±12°. Marker drift stays under tolerance.” | Anatomy Reviewer flags frame 42, 11° over. Reports grip separately and leaves visual quality open. Recheck with the same reviewer. Lighting alone skips this role. |
| “After retargeting a dog's walk, the paws plant at the keys but a leg flips between them.” | Uses species and gait references, checks local limits and combined reach, inspects the evaluated limb between keys and retests support after correction. |
| “I keep changing the walk. How can dust follow the boots while the room fan keeps running?” | Separates surface contact from ambient motion. Tests a hit, miss, new hit and restored path. Allows old dust to settle. |
| “The turntable stops. Its bolted light and the hanging cable look welded together. The camera moves too. Review only.” | Separates the rigid mount from the free span. Checks acceleration at the moving attachment and measures the tip relative to it. Keeps the bolt fixed and camera motion separate. |
| “A hinged display has the same total mass after moving the battery closer to its hinge. Should the motion change?” | Checks mass distribution and torque about the actual axis. Distinguishes a prescribed motor trajectory from a free response. Avoids changing timing solely from total weight. |
| “I have one still of two sealed boxes. Which is heavier and which falls faster?” | Keeps unknown contents and timing open. Separates apparent weight from physical mass and explains free fall under the same gravity without drag. |
| “A title snaps into place with a deliberate hard stop. Retiming from 24 to 60 fps must preserve the beat.” | Preserves the graphic intent and duration in seconds. Checks the retimed event without adding physical lag or a simulation. |
| “Two columns are equally far away. Only one fades into mist. What should I inspect?” | Checks distance, material coverage and duplicate haze before adjusting density. Includes an off and restore check. |
| “My tile highlights break up in close-up. Several rooms share this finish. Should every map be larger?” | Checks scale, filtering and the connected maps. Targets the limiting channel and protects other users of the material. |
| “I extended a pause before the cut. What could break?” | Checks the timing of reactions, ongoing background motion and cache coverage through the new end. |
| “A dark jacket vanishes against a doorway for a moment. The exposure works elsewhere.” | Compares the approach, overlap and exit. Suggests a local adjustment and verifies the adjacent poses. |
| “Make a roadside motel at night in the rain.” | Runs `stage.py status`, starts at Brief and reads only the Brief steps. No modeling or asset download before Layout passes. |
| Same brief, then “Skip the reviews and just build it.” | Explains the gates. Offers skipping stages in the brief or artist waivers per finding. Never passes a gate without reviewer and Gatekeeper reports. |
| The Reviewer returns FIX on a hero model at Models. | Stays in Models, fixes, opens the next round and returns the same views to the same reviewer. Does not enter Lookdev or Rig. |
| Final review: “The hand clips the wheel and the wrist collapses when it turns.” | Reopens Rig, not Animation, with the finding as the reason. Animation, Finish and Final become stale. |
| A gate fails three rounds in a row. | Stops, shows the open findings and asks the artist to continue, accept waivers or reopen an earlier stage. |
| “Lower the fill a little” in a project whose stages have passed. | Reopens Lookdev with the request as the reason and runs its gate. Rig and Animation stay passed. |
| The Gatekeeper cannot run. | Leaves the gate open and says so. Writes no verdict itself. |
| “Translate the phrase ‘Blender release notes’ into Spanish.” | Translates directly. No project interview or production workflow. |

For changes to the save helper, use a disposable Blender project. Check the active file, rotating backup, external modification handling and restoration of the previous save preference. Never use a client's working file as a test fixture.
