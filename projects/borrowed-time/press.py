"""Borrowed Time | original type plates and two film formats. Call from Bloodbeat root.
python projects/borrowed-time/press.py wide proof
python projects/borrowed-time/press.py wide master
Repeat for vertical. Run bloodbeat.ps1 audio borrowed-time first.
"""
import sys, shutil, math
from pathlib import Path
home=Path(__file__).resolve().parent
root=home.parents[1]
sys.path.insert(0,str(root/'tools'))
import project as pj
import production as pr
from bloodbeat import latest, verify
layout=sys.argv[1]
task=sys.argv[2]
spec=pj.read(home/'project.json')
plan=pj.plan(spec,home)
frames=plan['frames']
W,H=pj.SIZES[layout]
audio=latest(home.name,'audio')
a_report=pj.read(audio/'report.json')
for filename in ['score.blood','project.json']:
    assert a_report['inputs'][filename]==pr.digest(home/filename),'Mix is stale'
for output in a_report['checks']:
    assert output['sha256']==pr.digest(audio/output['file'])
stage=root/'.build'/(home.name+'-press-'+layout)
stage.mkdir(parents=True,exist_ok=True)
dest=root/'out'/home.name/('press-'+layout)
dest.mkdir(parents=True,exist_ok=True)

def build():
    shutil.copytree(pj.STUDIO,stage,dirs_exist_ok=True)
    pj.generate(spec,home,stage,layout)
    # Bake a condensed headline face from the local Windows installation.
    bake=(stage/'type.ps1').read_text()
    bake=bake.replace("'Times New Roman','Consolas'", "'Impact','Consolas'").replace('@(1,1,3)','@(0,1,3)')
    bake=bake.replace('$sz=330','$sz=if ($idx -eq 0) { 276 } else { 330 }')
    (stage/'type.ps1').write_text(bake)
    pr.shell(stage/'build.ps1','-Graphics')
    for i in range(3):
        pr.ff('-i',stage/'assets'/f'type{i}.png','-frames:v',1,'-pix_fmt','rgba','-f','rawvideo',stage/'cache'/f'type{i}.raw')
    shutil.copyfile(audio/'envelope.bin',stage/'cache'/'wave.raw')
    pj.write(stage/'inputs.json',pr.treehash(home))

def proofs(seq,tag='proof',cols=4):
    rows=3 if layout=='wide' else 2
    if layout=='vertical': cols=5
    width=388 if layout=='wide' else 238
    for i in range(0,len(seq),rows*cols):
        selected=seq[i:i+rows*cols]
        grid=f'{cols}x{math.ceil(len(selected)/cols)}'
        pr.frames_to_encoder(stage,selected,['-vf',f'scale={width}:-2:flags=lanczos,tile={grid}:padding=3:color=0x332e34','-frames:v',1,'-q:v','2',dest/f'{tag}-{i//(rows*cols)}.jpg'],W,H)
    print(dest,flush=True)

def master():
    if not (stage/'inputs.json').exists() or pj.read(stage/'inputs.json')!=pr.treehash(home) or not (stage/'cache'/'wave.raw').exists() or pr.digest(stage/'cache'/'wave.raw')!=pr.digest(audio/'envelope.bin'):
        build()
    take=pr.fresh(home.name,'film-'+layout)
    print('Take',take,flush=True)
    target=take/(layout+'.mp4')
    encode=['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','17','-b:v','9M','-maxrate','18M','-bufsize','30M','-spatial-aq','1','-aq-strength','6','-bf','3']
    if '--cpu' in sys.argv: encode=['-c:v','libx264','-preset','fast','-crf','17','-maxrate','20M','-bufsize','34M']
    args=['-i',audio/'soundtrack.m4a','-map','0:v','-map','1:a','-filter_threads','4',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*encode,
        '-profile:v','high','-level','4.2','-g','120','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-color_range','tv','-movflags','+faststart','-c:a','copy',
        '-metadata','title=Borrowed Time','-metadata','artist=Bloodbeat','-metadata','genre=House',target]
    pr.frames_to_encoder(stage,[],args,W,H)
    check=pr.check(target,frames,layout)
    assert pj.read(stage/'inputs.json')==pr.treehash(home)
    pj.write(take/'timeline.json',plan)
    pj.write(take/'report.json',dict(command='film-'+layout,checks=[check],inputs=pr.treehash(home),frames=frames,
              seconds=180,source=audio.name,engine=pr.treehash(pj.STUDIO),tools=pr.treehash(root/'tools')))
    print('Complete',target,flush=True)
if task=='proof':
    build()
    proofs([225*i+151 for i in range(48)])
elif task=='scan':
    proofs([int(x) for x in sys.argv[3:]],'scan')
elif task=='master':
    master()
elif task=='verify':
    verify(latest(home.name,'film-'+layout))
else:
    raise ValueError('Select proof, scan, master or verify')
