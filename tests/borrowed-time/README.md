# Borrowed Time

**Bloodbeat 001** · Instrumental house · 3:00 · 128 BPM · F♯ minor

![Borrowed Time sleeve](Borrowed-Time-Cover.jpg)

The tick of a wristwatch becomes the percussion. The clock turns into a record. At two minutes the dancers get the extra minute they asked for.

## Play

- [MP3 with cover art](Borrowed-Time.mp3) · 320 kbps
- [WAV master](Borrowed-Time.wav) · 24-bit, 48 kHz, stereo
- [Wide film](share/Borrowed-Time-Wide-Share.mp4) · 1920 × 1080, 60 fps
- [Portrait film](share/Borrowed-Time-Vertical-Share.mp4) · 1080 × 1920, 60 fps

The full-rate local video masters are `Borrowed-Time-Wide.mp4` and `Borrowed-Time-Vertical.mp4` beside this file. They are about 412 MB each and excluded from Git. The smaller copies retain the complete soundtrack and frame rate.

## Cue sheet

| Time | Music | Picture |
| --- | --- | --- |
| 0:00 | A bell, a tine and a ticking relay | The title hangs over a chrome clock. |
| 0:15 | Bass and stabs settle into the groove | The dial becomes a spinning record. |
| 0:30 | A short, plucked version of the hook | The floor is warm. The sky is blue. |
| 0:45 | The low end recedes into a drum roll | Eight marks fill up. The first countdown begins. |
| 1:00 | The full lead enters on the return of the kick | The word TIME ripples across seven lines. |
| 1:30 | The club falls away to a bell and electric piano | “If the music stops, do we have to go home?” |
| 1:45 | The watch and the lower lead trade replies | A request for one more minute. |
| 2:00 | Wider lead, octave answer, four on the floor | The second countdown releases into vermilion. |
| 2:30 | High variation on the original phrase | Four numbered posters count down. |
| 2:45 | The opening tine returns, then only the mechanism | The light comes up and the clock runs out. |

## Rebuild

Use the [project files](../../projects/borrowed-time/) with Bloodbeat on Windows x64. The project adds the locally installed Impact font and a separate type layout for each orientation. Run these commands at the repository root. The two master commands accept `--cpu` in place of NVIDIA hardware encoding.

```powershell
.\bloodbeat.ps1 doctor
.\bloodbeat.ps1 audio borrowed-time
.\bloodbeat.ps1 verify borrowed-time --take audio
python projects/borrowed-time/press.py wide proof
python projects/borrowed-time/press.py vertical proof
python projects/borrowed-time/press.py wide master
python projects/borrowed-time/press.py vertical master
```

Each pass creates a new take in `out/borrowed-time/`. To collect a new release, archive existing delivery files and checks first. The collection scripts refuse to overwrite them. Run `python tests/borrowed-time/collect.py` followed by `python tests/borrowed-time/share.py` (also supports `--cpu`).

## Review notes

The revised arrangement saves the sustained lead for the first drop and gives the later phrases a wider double. Decoding the full mix to mono preserved the main hook, bass rhythm and ticking outro. The first graphic proof had a pale record label on a pale background. The final proof uses dark ink and allows extra room for the opening title in portrait.

Each video contains 10,800 frames and the same encoded audio. The portrait near-black warning in [checks.json](checks.json) corresponds to the intentionally small word “STOPS” on a dark ground from 1:35.87 to 1:37.50. The typography and clock remain visible during the hold.
