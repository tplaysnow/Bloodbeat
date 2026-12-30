# Bloodbeat

![First Light, an original Bloodbeat music video](docs/first-light.jpg)

A local studio for composing songs, making music videos and directing product films. Start with a brief. Write a score in Blood. Give the music, camera, type and effects the same clock. Make a wide and a portrait cut with exactly the same audio.

The starting point is **Bloodbox / After Hours**, preserved at the Git tag `after-hours-v1`. This repository contains the film source, lab stills, synth and production tools. Neither application is needed. The second piece, **First Light**, shows a different visual world and a new tune using the same instruments.

## Ask an agent to produce something

Open this folder as your Codex project. [AGENTS.md](AGENTS.md) directs the session from the original request to a reviewed export. Try a brief like this one.

> Make a Bloodbeat ad for Hot Aisle. Make the fan hum become the bass line. Start in an empty rack and let one real player decision wake the room up. Give the payoff time to land. Use only supplied game captures, leave room for one dry joke and make both cuts. No voice.

The agent writes the original score, copy, timing and any custom scene code. The local tools build, render and test the work. No hosted model, daemon, API key or network connection is required for rendering. The starter score is a working example. Change it for every new release.

## First session on Windows x64

Use PowerShell 7, Git, Python 3.11+, Blood 0.0.23, LLVM clang, Visual Studio C++ x64 build tools, the Windows SDK and FFmpeg with ffprobe, libx264, AAC and libmp3lame. Picture needs a hardware OpenGL 3.3 compatibility context, Times New Roman and Consolas. This release was exercised with Python 3.13 and FFmpeg 8.0.1. Allow a few GB of free space for working copies and takes.

The build checks `$HOME\Downloads\blood-0.0.23-windows-x86_64` and `$env:ProgramFiles\LLVM\bin\clang.exe`. Set `BLOOD_HOME` to the directory containing Blood's `bin` directory and `BLOOD_CC` to the full clang executable path for other installations. Keep Python, Git and FFmpeg on PATH.

```powershell
.\bloodbeat.ps1 doctor
.\bloodbeat.ps1 preview first-light
.\bloodbeat.ps1 render first-light
.\bloodbeat.ps1 verify first-light
```

The first run compiles Blood locally. The CLI prints an absolute take directory on completion. If your shell restricts PowerShell scripts, use a trusted environment where the local build scripts are permitted.

## Start another project

```powershell
.\bloodbeat.ps1 new night-shift ad --title "Hot Aisle" --bpm 96 --brief "Let the server fans become the bass line."
.\bloodbeat.ps1 plan night-shift
.\bloodbeat.ps1 next night-shift
```

Edit the new `BRIEF.md`, `score.blood`, `project.json` and `assets` folder. An ad starts with two example captures to demonstrate the camera. Preview them, then replace the screens, focal points, copy and destination. Clear `sampleAssets` only after checking the replacements. The tool blocks final ad renders while the flag is set.

| Mode | What you direct | What render produces |
| --- | --- | --- |
| `song` | An instrumental or an arrangement using an authorized local track | WAV, MP3 and separate music and effects |
| `music-video` | A performance built around the track, shader and real amplitude envelope | Audio plus two 60 fps MP4s |
| `video` | A visual sequence, typography and score | Audio plus two 60 fps MP4s |
| `ad` | A product story with PNG captures, deliberate camera moves, evidence and a destination | Audio plus two 60 fps MP4s |

```powershell
.\bloodbeat.ps1 audio night-shift
.\bloodbeat.ps1 preview night-shift
.\bloodbeat.ps1 render night-shift
.\bloodbeat.ps1 verify night-shift
```

Use `--layout wide` or `--layout vertical` on preview or render for a single format. Preview builds the soundtrack and contact sheets, including the first and last frames. Use `verify <slug> --take preview` or `--take audio` to check those passes. Run `list` for current projects. Run `next <slug>` after a break to see which passes apply to the current inputs.

## Where things live

- [Creative playbook](docs/playbook.md) explains the timing, music and humor that made After Hours work. [Lessons](docs/lessons.md) keeps measured improvements and feedback.
- [Project format](docs/format.md) explains beats, scene types, effects, mastering and extensions. [First Light](projects/first-light/BRIEF.md) is a finished example.
- [Synth](studio/film/synth.blood), [foley](studio/film/foley.blood) and [scenes](studio/film/scenes.blood) are Blood. Shaders run on OpenGL. Python and PowerShell prepare the project and call the compiler. FFmpeg masters and encodes.
- `out/<slug>/<timestamp>-<pass>/` holds each take separately. `timeline.json` gives exact shots, `report.json` records hashes and measurements, `levels.json` gives codec trim and `REVIEW.md` is the listening and viewing checklist. A failed take can leave files behind. Look for a complete report and successful verification.
- `.build/` and `out/` are ignored. Keep important masters separately. The Git history contains editable sources. Only include assets cleared for source control.

## Protect the sound

```powershell
python -m unittest discover -s tests -v
.\bloodbeat.ps1 reference
```

The tests need no GPU. The reference command checks all 44 preserved source files, plays the historic arrangement through the current synth at 96 BPM and compares the raw music, original effects and finished stereo master byte for byte. Build versions can affect exact audio matches. Investigate differences before changing a fingerprint.

To reproduce the original film with its original tools in a temporary copy, run `.\bloodbeat.ps1 reference --render both`. The [original production notes](reference/after-hours/README.md) explain its shots, score and measurement scope. This archive path uses the original mix and renderer. It is independent of the new project templates.

## License

Copyright © 2026 TPlaysNow

Bloodbeat is free software. You can redistribute it and modify it under the [GNU General Public License, version 3](LICENSE) (`GPL-3.0-only`). It comes without any warranty, including the implied warranties of merchantability and fitness for a particular purpose.
