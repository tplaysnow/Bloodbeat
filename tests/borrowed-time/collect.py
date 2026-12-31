"""Package the verified masters from the Borrowed Time project. Run after both renders."""
import shutil
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0, str(root/'tools'))
from bloodbeat import latest
from production import check, digest, ff, frames_to_encoder, probe, run
from project import read, write, require

slug = here.name
audio = latest(slug, 'audio')
proof = read(audio/'report.json')
frames = 10800
assert proof['frames']==frames
target = 'Borrowed-Time'
def audio_hash(path):
    return run(['ffmpeg','-v','error','-i',path,'-map','0:a','-c:a','copy',
              '-f','hash','-hash','sha256','-'],capture=True).strip()

def assemble(folder):
    wav = folder/(target+'.wav')
    mp3 = folder/(target+'.mp3')
    sleeve = folder/(target+'-Cover.jpg')
    for item in proof['checks']:
        require(digest(audio/item['file'])==item['sha256'],'Wrong audio take')
    shutil.copyfile(audio/'master.wav',wav)
    stage = root/'.build'/(slug+'-press-vertical')
    frames_to_encoder(stage,[134],['-vf','crop=1080:1080:0:440','-q:v','1','-pix_fmt','yuvj444p','-frames:v',1,sleeve],1080,1920)
    ff('-i',wav,'-i',sleeve,'-map','0:a','-map','1:v','-c:v','copy','-c:a','libmp3lame','-b:a','320k',
       '-metadata','title=Borrowed Time','-metadata','artist=Bloodbeat','-metadata','track=1',
       '-metadata','album=Borrowed Time','-metadata','genre=House','-metadata','TBPM=128',
       '-metadata:s:v','title=Borrowed Time','-metadata:s:v','comment=Cover (front)',
       '-disposition:v','attached_pic','-id3v2_version','3',mp3)
    checks = [check(wav,frames),check(mp3,frames)]
    require(checks[-1]['truePeak']<=-1.0,'Leave more headroom in MP3')
    info = probe(mp3)['streams']
    require(any(s.get('disposition',{}).get('attached_pic') for s in info),'Cover missing')
    master = audio_hash(audio/'soundtrack.m4a')
    for fmt in ('wide','vertical'):
        source = latest(slug,'film-'+fmt)
        report = read(source/'report.json')
        require(report['source']==audio.name,'Wrong mix')
        movie = folder/(target+'-'+fmt.title()+'.mp4')
        shutil.copyfile(source/(fmt+'.mp4'), movie)
        require(digest(movie)==report['checks'][0]['sha256'],'Changed picture file')
        result = check(movie,frames,fmt)
        require(result['audioDigest']==master,'Different audio streams')
        checks.append(result)
    write(folder/'checks.json',dict(bpm=128,seconds=180,frames=frames,rate=48000,checks=checks,
                                    sleeve=dict(file=sleeve.name,sha256=digest(sleeve))))

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=root/'.build') as tmp:
        folder=Path(tmp)
        assemble(folder)
        files=list(folder.iterdir())
        for item in files:
            require(not (here/item.name).exists(),'Move the previous release before collecting a new take')
        for item in files:
            shutil.copyfile(item,here/item.name)
            require(digest(item)==digest(here/item.name),'Copy failed')
        print('Ready',here)
