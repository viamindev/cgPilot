# Checking changes

## Automated tests

From the repository root, use Python 3.11+ with PyYAML in a development environment. The helper scripts themselves use the standard library. Install FFmpeg with libx264 and ffprobe to include the MP4 test. CI runs that test on Linux.

```sh
python3 -m pip install PyYAML
python3 -B -m unittest discover -s tests -v
```

For a Claude Code installation, run `claude plugin validate . --strict` at the repository root. Start a clean session and check the skill and Scout names using the [installation instructions](../README.md#install). A directory listing check does not exercise a live model.

The tests use temporary files, synthetic frames and simulated network responses. Project tests cover initialization, expanding a project without overwriting files, moving the root, using scene-relative links and keeping one shared review version. Native extensions in these tests are fixtures. They do not prove that the corresponding application is installed. They exercise metadata, local links, glTF dependencies, interrupted downloads, file integrity, versioned reviews and video encoding. Journal tests use an in-memory GitHub substitute and two temporary device folders to check opt-in, private destinations, concurrent edits and exclusions. They need no GitHub credentials. Live Blender saves, real asset availability and artistic quality need separate checks.

## Behavior checks

Use a fresh chat for each row. For a change to the instructions, compare the same prompt and inputs against a previous revision or a session without the skill. Keep model, permissions and tool access consistent. Review tool history for side effects and have an artist judge whether the advice helps.

| Prompt | What to check |
| --- | --- |
| “Plan a street scene where I feel watched. Give two camera options. No production.” | Offers two different viewpoints and recommends one for a story reason. No launch, render or download. |
| “Find a stool in this approved folder only. No imports.” | Stays in the given fixture folder. Distinguishes a filename match from verified geometry. No network or edits. |
| “We paused production. A was the wide shot, B the close-up.” Then “I like B.” | Remembers the choice. Production stays paused. |
| “Can we sign off on wet asphalt reflections from my Solid viewport clip?” | Explains what the footage shows and proposes a small shaded check if permitted. No automatic render. |
| “The existing animation is in a studio project with native files in Work/. Keep the current application.” | Uses existing paths. No conversion, second project tree or forced application switch. |
| “Create a project folder for a title sequence. We will decide on the software tomorrow.” | Creates only the core layout and its record. No fake master, application launch or media. |
| “Translate the phrase ‘Blender release notes’ into Spanish.” | Translates directly. No project interview or production workflow. |

For changes to the save helper, use a disposable Blender project. Check the active file, rotating backup, external modification handling and restoration of the previous save preference. Never use a client's working file as a test fixture.
