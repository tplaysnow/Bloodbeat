# Project format · version 1

Each folder in `projects/` has its own score, manifest and brief. A project is executable source. Review unfamiliar Blood and shader files before building them.

## Clock and cuts

Tempo is integer BPM in 4/4. Beat zero is the first downbeat. The total is `bars × 4 × 60 / bpm` seconds. Valid range is 40–220 BPM, 1–512 bars, up to six minutes. Each boundary is rounded once from absolute time to the nearest 60 fps frame. There are 800 stereo sample frames per picture frame at 48 kHz. Scene end is the next start or the end of the track. Relative timing never accumulates rounding error.

This example is a complete manifest for an eight-bar video. Supply the project score alongside it.

```json
{
  "version": 1,
  "mode": "video",
  "bpm": 96,
  "bars": 8,
  "accent": "FF384C",
  "musicGain": 0.76,
  "effectsGain": 0.58,
  "scenes": [
    {"beat": 0, "kind": "orbit", "title": "Night Shift"},
    {"beat": 12, "kind": "type", "title": "Still awake?"},
    {"beat": 16, "kind": "wave", "title": "So are we."},
    {"beat": 24, "kind": "end", "title": "Night Shift", "sub": "Made in Blood"}
  ],
  "fx": [
    {"beat": 0, "kind": "click", "gain": 0.44, "pan": -0.2},
    {"beat": 16, "kind": "sweep", "gain": 0.52, "pan": 0.6}
  ]
}
```

Set `scenes` to an empty list for `song`. Other modes need a first scene at zero and strictly increasing frame numbers. Decimal beats are fine. Use at most 160 shots. Titles take 18 characters, or 36 in the lift. Subtitles take 44. The atlas supports printable ASCII, excluding double quotes, dollar signs and backslashes in scene text. Check the result in both orientations.

| kind | Direction |
| --- | --- |
| `lift` | Open the elevator and introduce the CRT. |
| `orbit` | Animate a ringed planet using the score energy and tempo. |
| `type` | Put one short line on black. |
| `wave` | Pair the type with actual stereo peaks measured four times per frame. |
| `demo` | Supply `file` relative to `assets/`, optional `focus` as [x,y] from 0 to 1 from top left, and `zoom` from 1 to 6. Use a PNG up to 24 MP and 8192 px per edge. Reuse a still across shots where helpful. Limit 79 distinct captures. |
| `aside` | Let the CRT put on glasses for a short interruption. |
| `stat` | Use `title` for the number and `sub` for its meaning. Add a nonempty `source` string with the evidence and scope. The source is recorded in the timeline. A human must check the claim. |
| `end` | Show one name and one destination. |

## Score and sound design

Open [the sample score](../projects/first-light/score.blood). Edit the hook, bass roots, voicings and rests first. The musical function writes `music.f32` to the stage. It receives the constants `BEAT` and `BAR` in seconds, `BARS`, `SECONDS`, `LENGTH` in samples per channel and `FRAMES`. Use `bus()` for a clean stereo pair.

```blood
let lead=bus()
play(mut lead,0,2.0*BEAT,69.0,0.75,0.15,-0.18)
chamber(mut lead,0.12,0.09)
```

The arguments after the bus are instrument, start in seconds, MIDI pitch, duration in beats, amplitude, optional pan and optional bend. Instrument numbers 0 through 5 select tine, strings, sub, keys, ribbon lead and sequencer. Use `kick`, `snap` and `hat` for percussion. Finish the mix with `export_pcm(mut lead,"music.f32")`, substituting your final stereo bus. The chamber combines a tempo-relative stereo delay with four lines of diffusion.

To supply an authorized local recording, add `"audio": "input.wav"` and `"audioCredit": "Artist, recording and permission"` to the manifest. The file lives under `assets/`. The tool uses its beginning, converts to stereo 48 kHz, trims to the project and rejects an insufficient duration. The supplied track follows the same mastering chain. Set the grid to match its tempo. There is no automatic beat detection.

Use `click`, `chirp`, `scan`, `hit` or `sweep` in `fx`. Gain runs 0–1.5, pan runs −1 to 1. The low hit is centered. A sweep crosses to the chosen side and needs at least 407 ms of preroll. Music and effects have independent linear gains up to 2. Start modestly. A project without effects produces a silent effects stem.

## Output and overrides

The studio provides float WAV stems before bus processing, a 24-bit master, an MP3 and, for visual projects, an AAC soundtrack. It checks codec peaks, trims from the lossless source if necessary and uses the same approved encode for both layouts. The final MP4s are H.264, BT.709, 1920×1080 and 1080×1920 at 60 fps. Loudness outside −18 to −12 LUFS and near-black intervals receive review notes. A test failure does not authorize replacing an approved master.

For bespoke direction, copy `studio/film/scenes.blood`, `stage.frag` or `grade.frag` into the project root and edit the copy. The stage uses these overrides automatically. Preserve the entry points, shader uniforms and frame clock. The default editor animates generated scenes and stills. A live-action clip track requires a new scene implementation. Use `tools/project.py` to extend the manifest and add validation tests before introducing a new shared shot type.
