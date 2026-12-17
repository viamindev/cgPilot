# ArtCraft workflow

Use the [ArtCraft apps](https://getartcraft.dev/apps) needed for this deliverable. Check the installed version, license, file support and available UI, CLI or API. Try one representative round trip before committing a sequence. If unsupported, preserve native work and propose a compatible free, open-source route. Report any conversion loss.

## Images and compositing

- **PhotoCraft** — Keep the original and editable layers. Export only needed plates, masks or textures. Check dimensions, profile, transparency and edges on light and dark backgrounds. Keep data maps ungraded.
- **EffectCraft** — Agree [passes](layout.md#render-and-compositing-handoff) with the 3D artist. Test actual channel access, frame numbering, alpha and color on import. Split unsupported layers losslessly. Check edges, grain, type, holds and motion at delivery size.
- **FilmCraft** — Assemble [shots](sequence.md) when editorial work needs a timeline. Keep approved picture timing, handles and source IDs. Check joins and relink originals before delivery.

## SoundCraft

1. Lock a picture guide, frame rate, cut points and start offset. Use actual event times. Map frames to samples from the timeline origin at the exact FPS. Reuse sonic identity across cuts. Change perspective with distance, motion and occlusion. Let ambience bridge a cut when useful.
2. Check [recording rights](rights.md) per file, including [Freesound](https://freesound.org/). Separate beds, foreground actions and returns. Keep clips, sync markers and automation editable. Use Python and NumPy for timing and signal processing. Label baked effects. Recheck affected cues after retiming.
3. Save the session with portable media. Default to stereo 48 kHz, 24-bit PCM WAV. Align the first sample to picture start. Mute guide audio when using the mix.
4. Reopen, bounce and listen in stereo and mono. Check sync, transitions, tails, loudness, true peak and decoding. FFmpeg and ffprobe can verify duration, streams and picture integrity. Distinguish listening from measurements and simulated playback.
