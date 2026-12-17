# ArtCraft workflow

Check [ArtCraft](https://getartcraft.dev/apps) versions, licenses, formats and available interfaces. Test one round trip before a sequence. If unsupported, preserve originals, propose an open-source alternative and report conversion loss.

## Images and compositing

- **PhotoCraft** — Preserve originals and layers. Export required plates, masks or textures. Check dimensions, profile, transparency and edges against light and dark. Keep data maps ungraded.
- **EffectCraft** — Agree [passes](layout.md#render-and-compositing-handoff). Blender → EffectCraft stays **UNVERIFIED** until you import a real render, export and compare. Mark **VERIFIED** only for tested versions, settings, formats and channels. Check numbering, alpha, color and edges. Split unsupported layers losslessly. Review grain, type, holds and motion at delivery size.
- **FilmCraft** — Cut [shots](sequence.md) with approved timing, handles and source IDs. Check joins and relink originals before delivery.

## SoundCraft

1. Lock picture guide, FPS, cuts and start offset. Map events to samples from timeline origin at exact FPS. Carry sound identity across cuts. Vary perspective with distance, motion and occlusion. Bridge cuts with ambience where useful.
2. Check [recording rights](rights.md) per file, including [Freesound](https://freesound.org/). Separate beds, foreground actions and returns. Keep clips, sync markers and automation editable. Use Python and NumPy for timing and signal processing. Label baked effects. Recheck affected cues after retiming.
3. Save the session with portable media. Default to stereo 48 kHz, 24-bit PCM WAV. Align the first sample to picture start. Mute guide audio when using the mix.
4. Reopen, bounce and listen in stereo and mono. Check sync, transitions, tails, loudness, true peak and decoding. Report [listening separately from measurements](review.md#one-version-per-shared-review).
