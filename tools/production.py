"""Render from clean staging copies. The compiler, GPU and audio engine are local."""
from array import array
from datetime import datetime
from pathlib import Path
import contextlib
import hashlib
import math
import re
import shutil
import subprocess as sp
import tempfile

from project import (FPS,RATE,ROOT,STUDIO,REFERENCE,OUT,SIZES,asset,generate,read,
                     require,slug,write)

def run(args,cwd=None,capture=False):
    res=sp.run(list(map(str,args)),cwd=cwd,stdout=sp.PIPE if capture else None,
               text=True,encoding='utf-8',errors='replace',check=True)
    return res.stdout if capture else None

SHELL = 'pwsh' if shutil.which('pwsh') else 'powershell.exe'

def shell(script,*args):
    return run([SHELL,'-NoProfile','-File',script,*args],script.parent)

def ff(*args,cwd=None):
    return run(['ffmpeg','-nostdin','-v','error','-xerror','-y',*args],cwd)

def probe(path):
    import json
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format',
                           '-of','json',path],capture=True))

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def treehash(folder):
    return {x.relative_to(folder).as_posix():digest(x) for x in sorted(folder.rglob('*'))
            if x.is_file() and '.git' not in x.parts and '__pycache__' not in x.parts}

def doctor():
    import sys
    require(sys.version_info>=(3,11),'Python 3.11 or newer is required')
    for exe in (SHELL,'ffmpeg','ffprobe','python','git'):
        path=shutil.which(exe)
        require(path, 'Missing on PATH: '+exe)
        print(f'{exe}   {path}')
    encoders=run(['ffmpeg','-hide_banner','-encoders'],capture=True)
    for codec in ('libx264','aac','libmp3lame'):
        require(codec in encoders,'FFmpeg needs '+codec)
    shell(STUDIO/'build.ps1','-Doctor')

@contextlib.contextmanager
def staging():
    # Keep compiler state, helper files and the package root out of both source trees.
    parent=ROOT/'.build'
    parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='take-',dir=parent) as path:
        yield Path(path)

def fresh(name,kind):
    dest=OUT/slug(name)/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+kind)
    dest.mkdir(parents=True)
    return dest

def reference_check(render=None):
    expected=read(ROOT/'reference'/'fingerprints.json')
    require(treehash(REFERENCE)==expected['files'],'Reference content differs from after-hours-v1')
    print('All reference files match the approved archive.',flush=True)
    with staging() as stage:
        shutil.copytree(REFERENCE,stage,dirs_exist_ok=True)
        if render:
            shell(stage/'render.ps1','-Layout',render.title())
        else:
            # Exercise the live synth against the original arrangement and its known good mix.
            shutil.copyfile(STUDIO/'film'/'synth.blood',stage/'film'/'synth.blood')
            write(stage/'film'/'clock.blood','namespace film\nconst BEAT: f32 = 0.625\nconst BAR: f32 = 2.5\n')
            shutil.copyfile(STUDIO/'build.ps1',stage/'build.ps1')
            shell(stage/'build.ps1')
            for mode in ['--score','--sound']:
                run([stage/'stage.exe',mode],stage)
            shell(stage/'mix.ps1')
        for name,expected_hash in expected['audio'].items():
            require(digest(stage/name)==expected_hash,f'Reference mismatch in {name}. Check toolchain versions.')
            print(name,'matches the approved render')
        if render:
            dest=fresh('after-hours','render')
            for f in stage.glob('Bloodbox-After-Hours-*.mp4'):
                check(f,4800,'vertical' if 'Vertical' in f.name else 'wide')
                shutil.copyfile(f,dest/f.name)
            print(dest)

def assemble(p,folder,stage,layout,video):
    shutil.copytree(STUDIO,stage,dirs_exist_ok=True)
    images=generate(p,folder,stage,layout)
    shell(stage/'build.ps1',*(['-Graphics'] if video else []))
    if video:
        for file,idx in images.items():
            ff('-i',file,'-frames:v',1,'-pix_fmt','rgba','-f','rawvideo',stage/'cache'/f'shot{idx}.raw')
        for i in range(3):
            ff('-i',stage/'assets'/f'type{i}.png','-frames:v',1,'-pix_fmt','rgba','-f','rawvideo',
               stage/'cache'/f'type{i}.raw')

def mix(p,folder,stage,dest,info):
    samples=info['samples']
    if 'audio' in p:
        ff('-i',asset(folder,p['audio']),'-vn','-ar',RATE,'-ac',2,'-af',
           f'aresample={RATE},atrim=end_sample={samples}','-f','f32le',stage/'music.f32')
    else:
        run([stage/'stage.exe','--score'],stage)
    run([stage/'stage.exe','--sound'],stage)
    raw=['-f','f32le','-ar',RATE,'-ac',2]
    for stem in ['music','effects']:
        file=stage/(stem+'.f32')
        require(file.stat().st_size==samples*8,stem+' must cover the whole project. Adjust bars or supply a longer track.')
        ff(*raw,'-i',file,'-c:a','pcm_f32le',dest/(stem+'.wav'))
    # Keep headroom for encoded inter-sample peaks. Render the same master in both layouts.
    chain=(f"[0:a]highpass=f=26,equalizer=f=265:width_type=o:w=1.3:g=-1.25,"
           f"equalizer=f=7200:width_type=o:w=1.75:g=1.5,volume={p.get('musicGain',.72)}[m];"
           f"[1:a]highpass=f=43,volume={p.get('effectsGain',.65)}[s];"
           "[m][s]amix=inputs=2:normalize=0:duration=first,acompressor=threshold=0.37:ratio=1.7:"
           "attack=14:release=120:makeup=1.07,alimiter=limit=0.75:attack=4:release=100:level=false:latency=true,"
           f"afade=t=out:st={info['seconds']-.115}:d=0.112[out]")
    ff(*raw,'-i',stage/'music.f32',*raw,'-i',stage/'effects.f32','-filter_complex',chain,
       '-map','[out]','-c:a','pcm_s24le',dest/'master.wav')
    # Test the actual codec outputs before committing to an expensive picture pass.
    # Each retry starts from the lossless original, never a previously encoded file.
    original=stage/'untrimmed.wav'
    shutil.copyfile(dest/'master.wav',original)
    trim=0.0
    for attempt in range(5):
        if attempt:
            ff('-i',original,'-af',f'volume={trim}dB','-c:a','pcm_s24le',dest/'master.wav')
        ff('-i',dest/'master.wav','-c:a','libmp3lame','-q:a',2,dest/'master.mp3')
        formats=['master.wav','master.mp3']
        if p['mode']!='song':
            ff('-i',dest/'master.wav','-c:a','aac','-b:a','320k',dest/'soundtrack.m4a')
            formats.append('soundtrack.m4a')
        peak=max(measure(dest/f)[1] for f in formats)
        if peak<=-1.0:
            break
        trim-=round(peak+1.3,2)
        print(f'Codec peak {peak} dBTP. Retrying at {trim:g} dB from source.',flush=True)
    else:
        raise ValueError('Reduce bus gain. Codec overshoot persists after five passes.')
    write(dest/'levels.json',dict(trimDB=trim,highestEncodedPeak=peak))
    # Four stereo sample peak measurements per picture frame. A quiet intro remains quiet.
    pcm=stage/'meter.pcm'
    ff('-i',dest/'master.wav','-f','s16le',pcm)
    require(pcm.stat().st_size==samples*4,'Mastering changed the number of audio samples')
    envelope=bytearray()
    with pcm.open('rb') as src:
        while block:=src.read(800):
            data=array('h',block)
            envelope.append(min(255,max(max(data),-min(data))//128))
    require(max(envelope)>2,'The mix is silent')
    (dest/'envelope.bin').write_bytes(envelope)

def frame_stills(stage,dest,info,layout):
    w,h=SIZES[layout]
    # One representative image from every shot, plus the opening and the last frame.
    selected=sorted({0,info['frames']-1} | {c['frame']+int((c['until']-c['frame'])*.74) for c in info['scenes']})
    folder=dest/(layout+'-stills')
    folder.mkdir()
    frames_to_encoder(stage,selected,['-frames:v',len(selected),'-pix_fmt','rgb24',
                                     folder/'%03d.png'],w,h)
    files=sorted(folder.glob('*.png'))
    require(len(files)==len(selected),'Missing preview stills')
    for file,n in zip(files,selected):
        file.rename(folder/f'frame-{n:06d}.png')
    page=12
    for j in range(0,len(files),page):
        count=min(page,len(files)-j)
        cols=min(count,4 if layout=='vertical' else 3)
        shape=f"{cols}x{math.ceil(count/cols)}"
        # Read sampled images once, avoiding full-frame raw sequences on disk.
        paths=sorted(folder.glob('frame-*.png'))[j:j+count]
        index=folder/'tiles.txt'
        write(index,''.join("file '"+x.name+"'\n" for x in paths))
        ff('-f','concat','-safe','1','-i',index,'-vf',
           f"scale={270 if layout=='vertical' else 528}:-2,tile={shape}:padding=4:color=0x2d272a",
           '-frames:v',1,dest/f'{layout}-sheet-{1+j//page}.png')
        index.unlink()

def frames_to_encoder(stage,frames,settings,w,h):
    # Pass bytes through an OS pipe. The Windows console never receives raw pixels.
    with sp.Popen([stage/'stage.exe',*map(str,frames)],cwd=stage,stdout=sp.PIPE) as player:
        try:
            command=['ffmpeg','-nostdin','-loglevel','error','-xerror','-y',
                     '-f','rawvideo','-pix_fmt','rgba','-s:v',f'{w}x{h}',
                     '-r',FPS,'-i','pipe:0',*settings]
            sp.run(list(map(str,command)),stdin=player.stdout,cwd=stage,check=True)
        finally:
            player.stdout.close()
            code=player.wait()
        require(code==0,f'Blood renderer failed ({code})')

def movie(stage,dest,layout,frames):
    w,h=SIZES[layout]
    target=dest/(layout+'.mp4')
    frames_to_encoder(stage,[],['-i',dest/'soundtrack.m4a','-map','0:v','-map','1:a',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264',
        '-preset','medium','-threads',12,'-crf','17.5','-maxrate','23M','-bufsize','36M',
        '-g',120,'-profile:v','high','-level','4.2','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-color_range','tv','-movflags','+faststart',
        '-c:a','copy',target],w,h)
    return check(target,frames,layout)

def check(path,frames,layout=None):
    """Decode through the end and report measured loudness. Never substitute a missing output."""
    streams=probe(path)['streams']
    audio=next(s for s in streams if s['codec_type']=='audio')
    require(int(audio['sample_rate'])==RATE and audio['channels']==2,'Expected stereo 48 kHz')
    tol=.08 if path.suffix=='.mp3' else .002
    require(abs(float(audio['duration'])-frames/FPS)<tol,'Audio duration mismatch')
    if layout:
        v=next(s for s in streams if s['codec_type']=='video')
        require(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='60/1'
                and (v['width'],v['height'])==SIZES[layout] and int(v['nb_frames'])==frames and
                abs(float(v['duration'])-frames/FPS)<.001,'Wrong picture format or frame count')
    loud,peak,quality=measure(path,layout)
    require(loud>-60 and peak<=0,f'Silent or overloaded export {path.name} ({loud} LUFS, {peak} dBTP)')
    return describe(path,layout,loud,peak,quality)

def measure(path,layout=None):
    cmd=['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-i',path,'-af','ebur128=peak=true']
    if layout:
        cmd+=['-vf','blackdetect=d=0.4:pix_th=0.07']
    quality=sp.run(cmd+['-f','null','-'],stderr=sp.PIPE,check=True,text=True,errors='replace').stderr
    loud=float(re.findall(r'I:\s+([-0-9.]+) LUFS',quality)[-1])
    peak=float(re.findall(r'Peak:\s+([-0-9.]+) dBFS',quality)[-1])
    return loud,peak,quality

def describe(path,layout,loud,peak,quality):
    warnings=[]
    if peak>-.8 or not -18<=loud<=-12:
        warnings.append('Listen to level and headroom')
    warnings.extend('Review near-black interval '+x for x in re.findall('black_start:([^\n]+)',quality))
    result=dict(file=path.name,sha256=digest(path),bytes=path.stat().st_size,LUFS=loud,truePeak=peak,
                notes=warnings)
    if layout:
        result['audioDigest']=run(['ffmpeg','-v','error','-i',path,'-map','0:a','-c','copy',
                                    '-f','hash','-hash','sha256','-'],capture=True).strip()
    print(path.name,loud,'LUFS',peak,'dBTP',*warnings,flush=True)
    return result
