# ArtCraft workflow

Check [ArtCraft](https://getartcraft.dev/apps) versions, licenses, formats and available interfaces. Test one round trip before a sequence. If unsupported, preserve originals, propose an open-source alternative and report conversion loss.

## MCP connection

1. On connection, call `craft_list_apps` on the ArtCraft gateway. Scope `craft_find_tools` to the required app, inspect `craft_describe_tool`, then use `craft_call_tool`. Reuse the gateway and known tool schemas while the session and version hold. If the app is missing, check its official `<app>-cli mcp` server over stdio. Install a matching server when authorized.
2. Read the current document, composition or timeline before writing. For an open window, verify a live connection. Older releases may require a desktop control port and the MCP server’s `--bridge` or `--connect` option. Preserve unsaved work. A headless server has its own state. Use it only for an intentional file-based task with no competing writer.
3. Use a native [batch](method.md#mcp-sessions-and-batches) when the exposed tool supports the required ordering and failure behavior. Otherwise issue sequential commands on the same connection. Read back layer, track or clip IDs before dependent edits. Save with native MCP commands and verify the result. Report missing operations with the app and version.

## Compositing and editing

- **FilmCraft** — Cut [shots](sequence.md) with approved timing, handles and source IDs. Check joins and relink originals before delivery.

### EffectCraft

For new productions, use [one master](layout.md#render-and-compositing-handoff) `.ecproj` with compositions for shots, edits and versions. Preserve existing files, paths and shot splits unless the artist approves migration. Save routine changes in place.

For a new version, duplicate the affected composition (`project.duplicate`) and name it by shot or edit and version (`SH010_v002`, `Edit_v003`). If a nested composition needs changes, duplicate and relink it within the new version. Share unchanged compositions and media.

To switch versions in the edit, use EffectCraft’s Replace Layer Source command (`layer.replaceSource`). Update layer names that matched the old source. Preserve custom names. Save and reopen the affected project when safe to check the active version, trims, audio controls and media links. Confirm the previous version still plays as before.

Agree [passes](layout.md#render-and-compositing-handoff). Blender → EffectCraft stays **UNVERIFIED** until you import a real render, export and compare. Mark **VERIFIED** only for tested versions, settings, formats and channels. Check numbering, alpha, color and edges. Split unsupported layers losslessly. Review grain, type, holds and motion at delivery size.

## SoundCraft

1. Lock picture guide, FPS, cuts and start offset. Map events to samples from timeline origin at exact FPS. Carry sound identity across cuts. Vary perspective with distance, motion and occlusion. Bridge cuts with ambience where useful.
2. Check [recording rights](rights.md) per file, including [Freesound](https://freesound.org/). Separate beds, foreground actions and returns. Keep clips, sync markers and automation editable. Use Python and NumPy for timing and signal processing. Label baked effects. Recheck affected cues after retiming.
3. Save the session with portable media. Default to stereo 48 kHz, 24-bit PCM WAV. Align the first sample to picture start. Mute guide audio when using the mix.
4. Reopen, bounce and listen in stereo and mono. Check sync, transitions, tails, loudness, true peak and decoding. Report [listening separately from measurements](review.md#one-version-per-shared-review).
