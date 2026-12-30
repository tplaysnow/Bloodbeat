"""Bloodbeat command line. See AGENTS.md for the creative workflow."""
import argparse
import shutil
import subprocess
import sys

from project import MODES, OUT, PROJECTS, ROOT, STUDIO, SIZES, create, plan, read, require, slug, write
from production import (assemble, check, digest, doctor, frame_stills, fresh, mix, movie,
                        reference_check, staging, treehash)

def latest(name,kind='render'):
    takes=sorted((OUT/slug(name)).glob('*-'+kind))
    require(takes,f'No {kind} for {name}')
    return takes[-1]

def source_files(folder):
    # Editorial notes can evolve after rendering without invalidating media.
    return {k:v for k,v in treehash(folder).items() if not k.lower().endswith('.md')}

def next_step(name):
    folder=PROJECTS/slug(name)
    p=read(folder/'project.json')
    info=plan(p,folder)
    brief(name,p,info)
    current=source_files(folder)
    engine=treehash(STUDIO)
    tools=treehash(ROOT/'tools')
    previous={}
    for report in sorted((OUT/name).glob('*/report.json')):
        r=read(report)
        inputs={k:v for k,v in r['inputs'].items() if not k.lower().endswith('.md')}
        if current==inputs and r['engine']==engine and r.get('tools')==tools:
            previous[r['command']]=report.parent
    if 'render' in previous:
        folder=previous['render']
        print('Review',folder/'REVIEW.md')
        print('Run verify',name,'and log human feedback in the brief. Approval is manual.')
    elif (p.get('sampleAssets') and 'preview' in previous):
        print('Replace demo assets and text, check permissions and set sampleAssets to false.')
    elif not previous:
        print('Read BRIEF.md, write the score and storyboard, then run audio',name)
    elif p['mode']!='song' and 'preview' not in previous:
        print('Listen to the full score, then run preview',name)
    else:
        print('Review the latest take, then run render',name)

def verify(dest):
    report=read(dest/'report.json')
    for file,checksum in report.get('support',{}).items():
        require(digest(dest/file)==checksum,'Changed file: '+file)
    encodes=set()
    for item in report['checks']:
        f=dest/item['file']
        require(digest(f)==item['sha256'],'Changed file: '+str(f))
        layout=f.stem if f.suffix=='.mp4' else None
        result=check(f,report['frames'],layout)
        if layout:
            encodes.add(result['audioDigest'])
    require(len(encodes)<=1,'Wide and vertical have different audio')
    print('Verified',dest)

def brief(name,p,info):
    scenes=info['scenes']
    warnings=[]
    if p.get('sampleAssets'):
        warnings.append('Sample Bloodbox screens. Replace both files, copy and CTA before release.')
    for c in scenes:
        if c['hold'] < (3.5 if c['kind'] in ['stat','demo'] else 1.6):
            warnings.append(f"Check reading time in scene {c['index']}.")
    print(f"{name}   {info['mode']}   {info['seconds']:g}s   {info['frames']} frames   {info['bpm']} BPM")
    for c in scenes:
        print(f"{c['seconds']:7.2f}s   {c['hold']:5.2f}s   {c['kind']:7}  {c.get('title','')}")
    for warning in warnings:
        print('Review:', warning)
    return warnings

def take(args):
    name=slug(args.name)
    folder=PROJECTS/name
    p=read(folder/'project.json')
    info=plan(p,folder)
    warnings=brief(name,p,info)
    if args.command=='render' and p.get('sampleAssets'):
        raise ValueError('Ad placeholder assets still in use. Preview is available. Replace them and clear sampleAssets.')
    dest=fresh(name,args.command)
    write(dest/'timeline.json',info)
    if args.command=='plan':
        print(dest)
        return
    visuals=p['mode']!='song' and args.command!='audio'
    layouts=(list(SIZES) if args.layout=='both' else [args.layout]) if visuals else ['wide']
    snapshot=treehash(folder)
    require(p==read(folder/'project.json'),'Project changed while planning. Retry.')
    engine=treehash(STUDIO)
    tools=treehash(ROOT/'tools')
    checks=[]
    for i,layout in enumerate(layouts):
        with staging() as stage:
            assemble(p,folder,stage,layout,visuals)
            if i==0:
                mix(p,folder,stage,dest,info)
                checks.append(check(dest/'master.wav',info['frames']))
                checks.append(check(dest/'master.mp3',info['frames']))
                if p['mode']!='song':
                    checks.append(check(dest/'soundtrack.m4a',info['frames']))
            if visuals:
                shutil.copyfile(dest/'envelope.bin',stage/'cache'/'wave.raw')
                frame_stills(stage,dest,info,layout)
                if args.command=='render':
                    checks.append(movie(stage,dest,layout,info['frames']))
    require(len({c['audioDigest'] for c in checks if 'audioDigest' in c})<=1,'Audio streams differ between layouts')
    require(snapshot==treehash(folder),'Project changed while rendering. Run the take again.')
    require(engine==treehash(STUDIO) and tools==treehash(ROOT/'tools'),'Studio changed during render. Retry.')
    masters={c['file'] for c in checks}
    support={k:v for k,v in treehash(dest).items() if k not in masters}
    write(dest/'report.json',dict(project=name,mode=p['mode'],command=args.command,tools=tools,support=support,
            frames=info['frames'],seconds=info['seconds'],inputs=snapshot,engine=engine,
            checks=checks,review=warnings))
    write(dest/'REVIEW.md','# '+name+' / '+args.command+'\n\n'+
          '\n'.join('- '+w for w in warnings+[n for c in checks for n in c['notes']])+
          '\n\n## Human and agent review\n\n- [ ] Listen through the full mix and the quiet tail.\n'
          '- [ ] Check the master and the mono fold-down at equal level.\n'
          '- [ ] For moving picture, check transitions and muted legibility at phone size.\n'
          '- [ ] Check each claim, screenshot, synthetic data and destination.\n'
          '- [ ] Log one specific improvement or the reason to keep the cut.\n')
    print('Complete',dest)

def main():
    parser=argparse.ArgumentParser(description='Bloodbeat | a local Blood music and motion studio')
    cmd=parser.add_subparsers(dest='command',required=True)
    cmd.add_parser('doctor',help='Check compiler, build tools, FFmpeg and Git')
    cmd.add_parser('list',help='List the projects on this machine')
    r=cmd.add_parser('reference',help='Check After Hours sources and rebuild its two audio stems')
    r.add_argument('--render',choices=['wide','vertical','both'],help='Also rebuild approved video')
    n=cmd.add_parser('new',help='Create a brief, score, storyboard and local assets directory')
    n.add_argument('name')
    n.add_argument('mode',choices=MODES)
    n.add_argument('--title')
    n.add_argument('--brief',help='Save the original request in BRIEF.md')
    guide=cmd.add_parser('next',help='Recommend the next pass for the current project and studio versions')
    guide.add_argument('name')
    n.add_argument('--bpm',type=int,default=100)
    for action in ['plan','audio','preview','render','verify']:
        sub=cmd.add_parser(action)
        sub.add_argument('name')
        if action in ['preview','render']:
            sub.add_argument('--layout',choices=['wide','vertical','both'],default='both')
        if action=='verify':
            sub.add_argument('--take',choices=['audio','preview','render'],default='render')
    args=parser.parse_args()
    if args.command=='doctor':
        return doctor()
    if args.command=='list':
        for f in PROJECTS.glob('*/project.json'):
            print(f.parent.name,read(f)['mode'])
        return
    if args.command=='next':
        return next_step(args.name)
    if args.command=='new':
        print('Created',create(args.name,args.mode,args.title,args.bpm,args.brief))
        return
    if args.command=='reference':
        return reference_check(args.render)
    if args.command=='verify':
        return verify(latest(args.name,args.take))
    return take(args)

if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,TypeError,OSError,IndexError,StopIteration,subprocess.CalledProcessError) as exc:
        sys.exit('Bloodbeat stopped: '+str(exc))
