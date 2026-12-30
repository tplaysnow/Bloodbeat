# Bloodbox | After Hours

An 80-second launch film. Each layout has its own camera and typography, rendered at 60 fps for 4,800 frames. Both use the same 48 kHz stereo soundtrack. Blood controls the animation, the product demo, the original synthesizers, all 32 bars of the score and the sound effects. Two original OpenGL shaders handle the 3D character and optical effects. FFmpeg decodes textures, balances the two audio buses and encodes the MP4. There is no narration.

## Build it offline

Extract the archive to a writable folder. On Windows x64, use the Blood 0.0.23 toolchain, LLVM clang, the Visual Studio x64 C++ build tools, the Windows SDK, a hardware OpenGL 3.3 compatibility driver and FFmpeg with libx264 and ffprobe on PATH. The type preparation script uses Windows Times New Roman and Consolas. Reserve 1.5 GB of free disk space. Extract to a writable directory and use PowerShell 7 in that directory.

```powershell
.\render.ps1
```

The script writes Bloodbox-After-Hours-Wide.mp4 at 1920 × 1080 and Bloodbox-After-Hours-Vertical.mp4 at 1080 × 1920. For one layout, use `.\render.ps1 -Layout Wide` or `.\render.ps1 -Layout Vertical`. Outputs with the same names are replaced. If your compiler lives outside the default 0.0.23 directory in Downloads, set `$env:BLOOD_HOME` to the folder containing Blood's bin directory. Use `$env:BLOOD_CC` to specify a different clang.exe.

The script compiles each format separately. After a two-format build the last stage.exe is vertical. To see the stats gag after a default build, run this in PowerShell 7.4 or later. Use 1920x1080 for a wide-only build.

```powershell
.\stage.exe 53.1 | ffmpeg -f rawvideo -pix_fmt rgba -s 1080x1920 -i pipe:0 -frames:v 1 preview.png
```

## Cue sheet

| Seconds | Action |
| --- | --- |
| 0–8.75 | The elevator bell sets the key of the instrumental. The mascot steps into the lobby. |
| 8.75–20 | Select node.exe, check the parent ID, then trace the tree back through PowerShell to Quill Code. |
| 20–27.5 | The rhythm drops out for the AI permission request. Decline it and check the log. |
| 27.5–35 | Switch from GPU hardware to individual apps. Node is decoding video. |
| 35–42.5 | Zoom in on a new device, then inspect its local address and latency. |
| 42.5–50 | Select Largest files. The top entry is a 64 GB virtual disk. |
| 50–55 | The music slows to a stop. The mascot puts on glasses to greet the benchmark crowd. |
| 55–70 | Compare the builds on disk, at first window response and in resident memory. |
| 70–75 | A shortened excerpt of the Blood timing code cues the last shot. The waveform uses peak samples from the score. |
| 75–80 | The mascot signs off as the opening melody returns. |

## Make changes

| File | Controls |
| --- | --- |
| film/cut.blood | Timeline, transitions, benchmark interlude, memory grid, code and waveform |
| film/demo.blood | App cameras, selected rows, permission and disk interactions |
| film/titles.blood | Title, two charts and end card |
| film/movement.blood and film/lift.frag | Elevator, CRT model, glasses, facial expressions and lighting |
| film/grade.frag | Reflection, glow, grain, highlights and transition blur |
| film/score.blood | Original 96 BPM instrumental, chord voicings, hook, percussion, tape stop and peak envelope |
| film/synth.blood | Oscillators, FM keys, resonant plucks, bass, drums, delays and diffusion |
| film/foley.blood and mix.ps1 | Physical cues, clicks, pans and mastering |
| film/engine.blood and film/draw.blood | Windows OpenGL context, artwork and text |
| film/main.blood | Frame loop, previews and audio modes |

The compiled program accepts `--score` to write music.f32 and cache/music.raw, and `--sound` to write effects.f32. Both stereo buffers are interleaved little-endian float32 at 48,000 samples per second. The music title requires the score pass. Run mix.ps1 after both to create master.wav. All three parts run automatically during render.

## Footage and measurements

The 22 product images come from the Bloodbox app's lab mode, using a 1200 by 780 window at 1.5 scale and synthetic PC data. Selected and hover states came from scripted input in that mode. The demo is illustrative. Rendering reads only the supplied files and build tools. It does not connect an AI client or inspect a live machine.

See the bloodbox directory in https://github.com/tplaysnow/Glassbox.

Benchmark figures come from the supplied Bloodbox and Glassbox performance study and accompanying workbook for December 28, 2026. One Windows x64 PC, i9-12900K, RTX 3090. The study had a restricted process list. The results describe these two builds on that machine. They do not isolate the effect of the language.

| Measure | Bloodbox | Glassbox | Difference |
| --- | ---: | ---: | ---: |
| Executable size | 4.15 MiB | 7.71 MiB | −46.2% |
| Median time from launch to first window reply | 255.70 ms | 360.24 ms | −29.0% |
| Median resident working set 1.35 seconds after launch | 97.12 MiB | 112.87 MiB | −13.9% |

There were 24 launches per build. The first message reply measures window responsiveness. It does not indicate a fully populated process list. Bloodbox had the lower working set in every pair at 1.35 seconds. Each check represents one pair. The percentage compares the two medians.
