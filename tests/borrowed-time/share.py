"""Encode smaller 1080p60 copies while preserving both the masters and the audio stream."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'tools'))
from production import check, ff
from project import read, require, write

folder=here/'share'
folder.mkdir(exist_ok=True)
checks=[]
for fmt in ['wide','vertical']:
    source=here/f'Borrowed-Time-{fmt.title()}.mp4'
    target=folder/f'Borrowed-Time-{fmt.title()}-Share.mp4'
    require(not target.exists(),'This share copy already exists.')
    settings=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr',
              '-multipass','fullres','-rc-lookahead','32','-bf','3','-b_ref_mode','middle',
              '-spatial-aq','1','-aq-strength','5']
    if '--cpu' in sys.argv: settings=['-c:v','libx264','-preset','medium']
    ff('-i',source,'-map','0:v:0','-map','0:a:0',*settings,
       '-b:v','3670k','-maxrate','3950k','-bufsize','7900k','-g','120',
       '-pix_fmt','yuv420p','-profile:v','high','-level','4.2',
       '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
       '-c:a','copy','-movflags','+faststart',target)
    record=check(target,10800,fmt)
    original=next(it for it in read(here/'checks.json')['checks'] if it['file']==source.name)
    require(record['audioDigest']==original['audioDigest'],'Audio mismatch')
    require(record['bytes']<100000000,'Review size')
    checks.append(record)
write(folder/'checks.json',dict(frames=10800,seconds=180,checks=checks))
