"""Two introductions, one bit-identical tune. Requires GPT Studio and FFmpeg."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE,BPM=16000,120
TICKS=30
LEAD=12
TUNE=('D4','A4','E4','F4','C5','A4',
      'G4','D5','A4','Bb4','F4','E4',
      'D4','A4','E4','F4','C5','D5')
MODES={'two-groups':3,'three-groups':2}

def score(group):
    p=Project(BPM,RATE,4002,'The Count Before the Tune')
    voices=(
        ('Tick',[dict(wave='sine',gain=.62),dict(wave='sine',ratio=3.01,gain=.16)],[.002,.035,.28,.048],0,.31),
        ('Knock',[dict(wave='sine',gain=.65),dict(wave='sine',ratio=2.97,gain=.11)],[.002,.051,.24,.06],-.12,.46),
        ('Porcelain',[dict(wave='sine',gain=.7),dict(wave='triangle',ratio=2.0,gain=.15)],[.009,.073,.5,.073],.13,.60),
        ('Glass',[dict(wave='sine',gain=.55),dict(wave='sine',ratio=2.006,gain=.2)],[.014,.11,.34,.11],-.24,.34),
    )
    with p.transaction():
        p.settings(master=.84)
        for name,osc,env,pan,vol in voices:
            p.instrument(name,'flute',oscillators=osc,adsr=env,vibrato=0)
            p.track(name,name)
            p.mix(name,volume=vol,pan=pan)
            p.pattern(name,length=TICKS/2)
            p.place(name,name)
        for t in range(LEAD):
            p.note('Tick','F#5',t/2,.08,velocity=.58)
            if t%group==0:
                p.note('Knock','D3',t/2,.10,velocity=.84)
        for i,n in enumerate(TUNE):
            p.note('Porcelain',n,(LEAD+i)/2,.34,velocity=.73)
        for tick,pitches in [(12,('D3','A3')),(18,('G3','D4')),(24,('D3','A3'))]:
            for n in pitches:
                p.note('Glass',n,tick/2,2.55,velocity=.48)
        p.marker('Count in',0)
        p.marker('Same tune begins',LEAD/2)
    return p

def pcm(file):
    with wave.open(str(file),'rb') as wavefile:
        assert (wavefile.getframerate(),wavefile.getnchannels(),wavefile.getsampwidth())==(RATE,2,2)
        return wavefile.readframes(wavefile.getnframes())

def energy(body):
    return sum(x*x for (x,) in struct.iter_unpack('<h',body))

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    clips={}
    # Stereo signed 16-bit PCM, four bytes per frame.
    pulse=RATE
    with TemporaryDirectory() as tmp:
        wavefile=Path(tmp)/'clip.wav'
        again=Path(tmp)/'reopen.wav'
        for variant,group in MODES.items():
            p=score(group)
            native=out/(variant+'.gstudio')
            p.save(native)
            p.wav(wavefile,tail=.25)
            q=Project.load(native)
            q.wav(again,tail=.25)
            raw=pcm(wavefile)
            assert p.data==q.data and raw==pcm(again)
            assert max(abs(v) for (v,) in struct.iter_unpack('<h',raw)) in range(2500,30000)
            target=out/(variant+'.flac')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(wavefile),'-map_metadata','-1',
                            '-compression_level','12',str(target)],check=True)
            dec=subprocess.check_output(['ffmpeg','-v','error','-i',str(target),'-f','s16le','-'])
            assert dec==raw
            clips[variant]=dec
            a,b=[energy(dec[t*pulse:t*pulse+(pulse//12)*4]) for t in (0,1)]
            assert a>3*b>0
    left,right=clips.values()
    cut=LEAD*pulse
    # The guide's differences stop before the common 3.00-second entrance.
    assert left[:cut]!=right[:cut] and left[cut:]==right[cut:]
    assert len(left)==len(right)==(TICKS*pulse+pulse)
    for t in range(LEAD):
        distinct=left[t*pulse:(t+1)*pulse]!=right[t*pulse:(t+1)*pulse]
        assert distinct==((t%2==0) != (t%3==0))
    report={'sample_rate':RATE,'frames':len(left)//4,'common_start_frame':cut//4,
            'pulse_seconds':.25,'melody':TUNE,
            'accent_ticks':{name:list(range(0,LEAD,d)) for name,d in MODES.items()},
            'common_tail_sha256':hashlib.sha256(left[cut:]).hexdigest()}
    (out/'timing.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f"{report['frames']} frames per take; {len(left[cut:])//4} identical frames from 3.00 seconds onward.")

if __name__=='__main__':
    build(Path(__file__).resolve().parent)
