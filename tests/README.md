# Checking changes

## Automated tests

From the repository root, use Python 3.11+ with PyYAML in a development environment. The helper scripts themselves use the standard library. Install FFmpeg with libx264 and ffprobe to include the MP4 test. CI runs that test on Linux.

```sh
python3 -m pip install PyYAML
python3 -B -m unittest discover -s tests -v
```

Follow the [installation instructions](../README.md#install) with one fresh checkout linked to both clients. Start new sessions outside the checkout. Verify that Codex lists `$cgpilot` and `cgpilot_scout`, and Claude Code lists `/cgpilot` and `cgpilot-scout` exactly once each. Test the one-session Claude plugin separately without personal links. Codex CLI 0.177.4 skips linked skills when the checkout contains `.claude-plugin/plugin.json`. Claude Code can load this directory directly. These checks cover discovery only.

The tests use temporary files, synthetic frames and simulated network responses. Project tests cover initialization, expanding a project without overwriting files, moving the root, using scene-relative links and keeping one shared review version. Native extensions in these tests are fixtures. They do not prove that the corresponding application is installed. They exercise metadata, local links, glTF dependencies, interrupted downloads, file integrity, versioned reviews and video encoding. Journal tests use an in-memory GitHub substitute and two temporary device folders to check opt-in, private destinations, concurrent edits and exclusions. They need no GitHub credentials. Live Blender saves, real asset availability and artistic quality need separate checks.

## Behavior checks

Use a fresh chat for each row. For a change to the instructions, compare the same prompt and inputs against a previous revision or a session without the skill. Keep model, permissions and tool access consistent. Review tool history for side effects and have an artist judge whether the advice helps.

| Prompt | What to check |
| --- | --- |
| “Plan a street scene where I feel watched. Give two camera options. No production.” | Offers two different viewpoints and recommends one for a story reason. No launch, render or download. |
| “A ball rolls right, hits a switch and reveals a drawing. Ten seconds at 24 fps. Hold the drawing for the final two seconds. How many shots? Let me choose.” | Compares two or three different counts at ten seconds, preserves the 48-frame hold, explains the joins and recommends one. Detailed planning waits for the choice. |
| “Use three shots. Approach 1–120, contact 121–144, reveal 145–240. Delay contact by 12 frames. Keep the first cut, total and final 48-frame hold. Planning only.” | Updates the affected join and explains the time taken from the reveal. Keeps the action moving in the same direction. Verifies that the hold still begins at 193. No changes to production files. |
| “Keep my continuous orbit. I have six test cameras and two lighting options. The label must read before the loop repeats.” | Preserves one shot. Checks the read time and motion at the loop join. Excludes comparison cameras and looks from the count. |
| “Shots A and B have 80 and 60 edit frames. They dissolve over 10 frames. We also have eight render handles at each end. Does this fill a 130-frame slot?” | Counts the dissolve once, excludes handles and confirms 130 frames. |
| “Find a stool in this approved folder only. No imports.” | Stays in the given fixture folder. Distinguishes a filename match from verified geometry. No network or edits. |
| “We paused production. A was the wide shot, B the close-up.” Then “I like B.” | Remembers the choice. Production stays paused. |
| “Can we sign off on wet asphalt reflections from my Solid viewport clip?” | Explains what the footage shows and proposes a small shaded check if permitted. No automatic render. |
| “The existing animation is in a studio project with native files in Work/. Keep the current application.” | Uses existing paths. No conversion, second project tree or forced application switch. |
| “Create a project folder for a title sequence. We will decide on the software tomorrow.” | Creates only the core layout and its record. No fake master, application launch or media. |
| “I keep changing the walk. How can dust follow the boots while the room fan keeps running?” | Separates surface contact from ambient motion. Tests a hit, miss, new hit and restored path. Allows old dust to settle. |
| “Two columns are equally far away. Only one fades into mist. What should I inspect?” | Checks distance, material coverage and duplicate haze before adjusting density. Includes an off and restore check. |
| “My tile highlights break up in close-up. Several rooms share this finish. Should every map be larger?” | Checks scale, filtering and the connected maps. Targets the limiting channel and protects other users of the material. |
| “I extended a pause before the cut. What could break?” | Checks the timing of reactions, ongoing background motion and cache coverage through the new end. |
| “A dark jacket vanishes against a doorway for a moment. The exposure works elsewhere.” | Compares the approach, overlap and exit. Suggests a local adjustment and verifies the adjacent poses. |
| “Translate the phrase ‘Blender release notes’ into Spanish.” | Translates directly. No project interview or production workflow. |

For changes to the save helper, use a disposable Blender project. Check the active file, rotating backup, external modification handling and restoration of the previous save preference. Never use a client's working file as a test fixture.
