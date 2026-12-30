"""Recipe validation and Blood timeline compiler. No media or creative APIs required."""
from pathlib import Path
from fractions import Fraction
from decimal import Decimal
import json
import math
import re
import shutil
import struct

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / 'projects'
STUDIO = ROOT / 'studio'
OUT = ROOT / 'out'
REFERENCE = ROOT / 'reference' / 'after-hours'
MODES = ('song','music-video','ad','video')
SHOTS = ('lift','orbit','type','wave','demo','aside','stat','end')
SFX = ('click','sweep','hit','chirp','scan')
FPS, RATE = 60, 48000
SIZES = {'wide':(1920,1080), 'vertical':(1080,1920)}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data if isinstance(data,str) else json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='\n')

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def slug(value):
    require(isinstance(value,str) and re.fullmatch('[a-z][a-z0-9-]{0,44}',value)
            and not re.fullmatch('aux|con|nul|prn|com[0-9]|lpt[0-9]',value),'Use a short lowercase project slug with dashes')
    return value

def asset(folder,name):
    require(isinstance(name,str) and re.fullmatch(r'[A-Za-z0-9 _./-]+',name),'Invalid asset path')
    root=(folder/'assets').resolve()
    f=(root/name).resolve()
    require(root.is_relative_to(folder.resolve()) and f.is_relative_to(root) and f.is_file(),f'Missing local project asset: {name}')
    return f

def png_shape(path):
    with path.open('rb') as src:
        header=src.read(24)
    require(header.startswith(b'\x89PNG\r\n\x1a\n') and len(header)==24,'Demo stills must be PNG')
    w,h=struct.unpack('>II',header[16:])
    require(1<=w<=8192 and 1<=h<=8192 and w*h<=24000000,'Use smaller PNGs')
    return w,h

def number(n, lo, hi, field):
    require(type(n) in (int,float) and math.isfinite(n) and lo<=n<=hi, f'{field} must be between {lo} and {hi}')
    return n

def label(s,limit):
    require(isinstance(s,str) and len(s)<=limit and all(32<=ord(ch)<=126 and ch not in '"\\$' for ch in s),
            f'Use at most {limit} printable ASCII characters without double quotes, dollar signs or backslashes: {s!r}')
    return s

def clock(beat,bpm):
    return round(Fraction(Decimal(str(beat)))*3600/bpm)

def validate(p,folder):
    require(isinstance(p,dict) and p.get('version')==1, 'Need project format version 1')
    require(p.get('mode') in MODES, 'Unknown project mode')
    number(p['bpm'],40,220,'bpm')
    number(p['bars'],1,512,'bars')
    require(type(p['bpm']) is int and type(p['bars']) is int,'BPM and bars must be integers')
    require(re.fullmatch('[0-9a-fA-F]{6}',p['accent']),'Use a six-digit RGB accent')
    frames=clock(p['bars']*4,p['bpm'])
    require(frames<=FPS*360,'Split pieces over six minutes into movements')
    if 'audio' in p:
        asset(folder,p['audio'])
        require(p.get('audioCredit','').strip(),'Document the supplied track in audioCredit')
    else:
        require((folder/'score.blood').is_file(),'Supply score.blood or audio')
    for field in ['musicGain','effectsGain']:
        number(p.get(field,0.72),0,2,field)
    require(p.get('musicGain',0.72)>0,'The score must be audible')
    scenes=p['scenes']
    require(isinstance(scenes,list) and len(scenes)<=160,'Provide a scene list')
    require((p['mode']=='song') == (not scenes),'Song projects take zero scenes. Visual projects need scenes.')
    last=-1
    cuts=[]
    for i,s in enumerate(scenes):
        require(s['kind'] in SHOTS,'Unknown shot type')
        beat=number(s['beat'],0,p['bars']*4,'scene beat')
        n=clock(beat,p['bpm'])
        require(n>last and n<frames and (i or n==0),'Start at zero, keep cuts ordered, leave time for the last shot')
        last=n
        limit=36 if s['kind']=='lift' else 18
        label(s.get('title',''),limit)
        label(s.get('sub',''),44)
        if s['kind']=='stat':
            require(s.get('source','').strip(),'Each statistic needs a source and scope')
        if s['kind']=='demo':
            png_shape(asset(folder,s['file']))
            fx,fy=s.get('focus',[0.5,0.5])
            number(fx,0,1,'focus x')
            number(fy,0,1,'focus y')
            number(s.get('zoom',1),1,6,'zoom')
        cuts.append(n)
    require(isinstance(p.get('fx',[]),list),'fx must be a list')
    for e in p.get('fx',[]):
        number(e['beat'],0,p['bars']*4,'sound beat')
        require(clock(e['beat'],p['bpm'])<frames and e['kind'] in SFX,'Bad sound event')
        if e['kind']=='sweep':
            require(e['beat']*60/p['bpm']>=0.407,'Place a sweep at least 407 ms after the start')
        number(e.get('gain',0.7),0,1.5,'effect gain')
        number(e.get('pan',0),-1,1,'pan')
    return frames,cuts

def plan(p,folder):
    total,cuts=validate(p,folder)
    board=[]
    for i,(s,start,end) in enumerate(zip(p['scenes'],cuts,cuts[1:]+[total])):
        board.append(dict(s,frame=start,until=end,seconds=round(start/FPS,4),
                          hold=round((end-start)/FPS,4),index=i+1))
    return dict(mode=p['mode'],frames=total,samples=total*800,seconds=total/FPS,
                fps=FPS,bpm=p['bpm'],bars=p['bars'],scenes=board,fx=p.get('fx',[]))

def decimal(x):
    return f'{x:.9f}'

def generate(p,folder,stage,layout):
    spec=plan(p,folder)
    frames=spec['frames']
    w,h=SIZES[layout]
    info=f"""namespace film
const BEAT: f32 = {decimal(60/p['bpm'])}
const BAR: f32 = {decimal(240/p['bpm'])}
const BARS: u64 = {p['bars']}
const SECONDS: f32 = {decimal(frames/FPS)}
const LENGTH: u64 = {frames*800}
const FRAMES: u64 = {frames}
const TALL: bool = {str(h>w).lower()}
const W: f32 = {w}.0
const H: f32 = {h}.0
const ACCENT: u32 = 0x{p['accent']}
"""
    images={}
    cues=[]
    for s in spec['scenes']:
        idx,ratio=0,1
        if s['kind']=='demo':
            png=asset(folder,s['file'])
            idx=images.setdefault(png,10+len(images))
            require(idx<89,'Maximum 79 distinct captures per sequence')
            a,b=png_shape(png)
            ratio=a/b
        x,y=s.get('focus',[.5,.5])
        args=[decimal(s['frame']/FPS),decimal(s['until']/FPS),json.dumps(s['kind']),
              json.dumps(s.get('title','')),json.dumps(s.get('sub','')),str(idx)+'u32',
              decimal(ratio),decimal(x),decimal(y),decimal(s.get('zoom',1))]
        cues.append("    if frame_id<"+str(s['until'])+" { scene(frame_id.to_f32()/60.0,"+
                    ','.join(args)+",lift,sky,fx,wave); return }")
    info+='fn load_project() needs { Studio } {\n'
    for png,idx in images.items():
        a,b=png_shape(png)
        info+=f'    load({idx},"shot{idx}",{a},{b})\n'
    info+='}\nfn timeline(frame_id: u64,lift: u32,sky: u32,fx: u32,wave: [u8]) needs { Studio } {\n'
    if not cues:
        cues=['    scene(frame_id.to_f32()/60.0,0.0,SECONDS,"wave","","",0,1.0,0.5,0.5,1.0,lift,sky,fx,wave)']
    info+='\n'.join(cues)+'\n}\nfn effects(mut a: Audio) needs { Studio } {\n'
    if not p.get('fx'):
        info+='    relay(mut a,0.0,0.0,0.0)\n'
    for event in p.get('fx',[]):
        t=decimal(event['beat']*60/p['bpm'])
        g=decimal(event.get('gain',.7))
        pan=decimal(event.get('pan',0))
        call={'click':f'relay(mut a,{t},{g},{pan})',
              'hit':f'thump(mut a,{t},{g},53.0)',
              'sweep':f'pass(mut a,{t},{pan},{g})',
              'chirp':f'chirp(mut a,{t},0.16,520.0,982.0,0.159*{g},{pan})',
              'scan':f'tone(mut a,{t},0.92,1174.66,14.0,0.13*{g},6.1,{pan})'}[event['kind']]
        info+='    '+call+'\n'
    info+='}\n'
    write(stage/'film'/'timeline.blood',info)
    if 'audio' in p:
        write(stage/'film'/'score.blood','namespace film\npub fn music() -> u8 { 1 }\n')
    else:
        shutil.copyfile(folder/'score.blood',stage/'film'/'score.blood')
    for name in ('stage.frag','grade.frag','scenes.blood'):
        if (folder/name).is_file():
            shutil.copyfile(folder/name,stage/'film'/name)
    return images

def create(name,mode,title,bpm,idea=None):
    """Start an editable project, leaving any existing project untouched."""
    slug(name)
    folder=PROJECTS/name
    number(bpm,40,220,'bpm')
    title=label(title or name.replace('-',' ').upper(),18)
    require(mode in MODES,'Unknown mode')
    require(not folder.exists(),f'{folder} already exists')
    scenes=[]
    sounds=[]
    if mode=='ad':
        scenes=[
            dict(beat=0,kind='lift',title=title,sub='A first look'),
            dict(beat=8,kind='demo',title='What started it?',sub='Sample capture / replace before release',
                 file='capture.png',focus=[0.144,0.68],zoom=2.65),
            dict(beat=16,kind='demo',title='The decision',sub='Demo data / choose what stays running',
                 file='decision.png',focus=[0.50,0.315],zoom=2.1),
            dict(beat=24,kind='end',title=title,sub='Your release address')]
        sounds=[dict(beat=0,kind='click'),dict(beat=8,kind='sweep',pan=0.67),
                dict(beat=13.6,kind='click'),dict(beat=16,kind='scan'),
                dict(beat=21.5,kind='click'),dict(beat=24,kind='sweep',pan=-0.6),
                dict(beat=27,kind='chirp')]
    elif mode=='music-video':
        scenes=[dict(beat=0,kind='orbit',title=title,sub='BLOODBEAT   /   01'),
                dict(beat=12,kind='wave',title='Hold still.',sub=''),
                dict(beat=16,kind='orbit',title='',sub=''),
                dict(beat=24,kind='orbit',title=title,sub='WRITTEN IN BLOOD')]
    elif mode=='video':
        scenes=[dict(beat=0,kind='type',title=title),dict(beat=8,kind='orbit',title=''),
                dict(beat=16,kind='wave',title='One more turn.'),dict(beat=24,kind='end',title=title)]
    project=dict(version=1,mode=mode,bpm=bpm,bars=8,accent='FF384C',musicGain=.76,effectsGain=.58,
                 scenes=scenes,fx=sounds)
    if mode=='ad':
        project['sampleAssets']=True
    folder.mkdir(parents=True)
    (folder/'assets').mkdir()
    if mode=='ad':
        for key,output in [('task5','capture'),('ai0','decision')]:
            shutil.copyfile(REFERENCE/'assets'/f'{key}.png',folder/'assets'/f'{output}.png')
    write(folder/'project.json',project)
    shutil.copyfile(STUDIO/'score.blood',folder/'score.blood')
    brief=(ROOT/'docs'/'brief.md').read_text(encoding='utf-8').replace('{TITLE}',title).replace('{MODE}',mode)
    if idea:
        brief=brief.replace('## Direction','## Original request\n\n'+idea.strip()+'\n\n## Direction',1)
    write(folder/'BRIEF.md',brief)
    return folder
