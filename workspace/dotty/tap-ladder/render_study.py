"""Render one GPT Studio tap and arrange it at five integer sample periods."""
from hashlib import sha256
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE=12000
RATES=(6,12,24,48,96)
STAGE=RATE*3//2
FRAME=4

def project():
    p=Project(240,RATE,338,'The Knock Becomes a Note')
    with p.transaction():
        p.settings(master=.7)
        p.instrument('Walnut tap','flute',oscillators=[
            {'wave':'sine','ratio':1,'gain':.72},
            {'wave':'sine','ratio':2.17,'gain':.19},
            {'wave':'sine','ratio':3.61,'gain':.10}],
            adsr=[.00045,.003,.12,.002],vibrato=0)
        p.track('Walnut tap','Walnut tap')
        p.pattern('Strike',length=1)
        p.place('Walnut tap','Strike',0)
        p.note('Strike','E5',0,.025,velocity=.83)
    return p

def read_wav(file):
    with wave.open(str(file),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,2,RATE)
        return w.readframes(w.getnframes())

def lossless(pcm,label,temp,root):
    wav=temp/'export.wav'
    with wave.open(str(wav),'wb') as w:
        w.setparams((2,2,RATE,0,'NONE','not compressed'))
        w.writeframes(pcm)
    out=root/(label+'.flac')
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-map_metadata','-1',
                    '-compression_level','12',str(out)],check=True)
    check=subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-f','s16le','-'])
    assert check==pcm

def arrange(tap):
    tracks=[]
    for hz in RATES:
        assert RATE%hz==0
        period=RATE//hz
        assert STAGE%period==0
        assert len(tap)<period*FRAME
        track=bytearray(STAGE*FRAME)
        for start in range(0,len(track),period*FRAME):
            track[start:start+len(tap)]=tap
        tracks.append(bytes(track))
    return b''.join(tracks)

def verify(tap,ladder):
    stages=[]
    for ix,hz in enumerate(RATES):
        clip=ladder[ix*STAGE*FRAME:(ix+1)*STAGE*FRAME]
        period=RATE//hz
        assert len(clip)==STAGE*FRAME
        # Inspect the copy offsets in an independent parser: group runs
        # by period, recover each tap, and require all other bytes silent.
        frames=[f for f in struct.iter_unpack('<hh',clip)]
        first=[f for f in struct.iter_unpack('<hh',tap)]
        for j in range(0,len(frames),period):
            assert frames[j:j+len(first)]==first
            assert all(f==(0,0) for f in frames[j+len(first):j+period])
        block=clip[:period*FRAME]
        assert all(block!=block[:sub*FRAME]*(period//sub)
                   for sub in range(1,period) if period%sub==0)
        energy=sum(l*l+r*r for l,r in frames)
        rms=math.sqrt(energy/(2*STAGE))
        stages.append({'taps_per_second':hz,'start_frame':ix*STAGE,'frames':STAGE,
                       'period_frames':period,'strikes':STAGE//period,
                       'rms_pcm16':round(rms,3),'energy_pcm16_squared':energy})
    energy0=stages[0]['energy_pcm16_squared']
    assert energy0>0 and all(row['energy_pcm16_squared']==energy0*2**i for i,row in enumerate(stages))
    return stages

def level_match(ladder):
    """Scale every sample in a stage by one gain, keeping all tap positions."""
    sections=[]
    for i,hz in enumerate(RATES):
        raw=ladder[i*STAGE*FRAME:(i+1)*STAGE*FRAME]
        gain=math.sqrt(RATES[0]/hz)
        take=b''.join(struct.pack('<h',round(v*gain)) for v, in struct.iter_unpack('<h',raw))
        period=RATE//hz*FRAME
        assert take==take[:period]*(len(take)//period)
        sections.append(take)
    return b''.join(sections)


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        temp=Path(tmp)
        p=project()
        file=root/'tap.gstudio'
        p.save(file)
        wav=temp/'original.wav'
        p.wav(wav,tail=0)
        raw=read_wav(wav)
        loaded=Project.load(file)
        assert loaded.data==p.data
        loaded.wav(wav,tail=0)
        assert read_wav(wav)==raw
        end=max(i+1 for i,f in enumerate(struct.iter_unpack('<hh',raw)) if f!=(0,0))
        tap=raw[:end*FRAME]
        assert 0<end<RATE//RATES[-1]
        ladder=arrange(tap)
        stages=verify(tap,ladder)
        lossless(tap,'tap',temp,root)
        lossless(ladder,'ladder',temp,root)
        leveled=level_match(ladder)
        assert leveled[:STAGE*FRAME]==ladder[:STAGE*FRAME]
        lossless(leveled,'level-matched',temp,root)
        for i,row in enumerate(stages):
            part=leveled[i*STAGE*FRAME:(i+1)*STAGE*FRAME]
            rms=math.sqrt(sum(v*v for v, in struct.iter_unpack('<h',part))/(2*STAGE))
            assert abs(rms-stages[0]['rms_pcm16'])<.4
            row['level_matched_rms_pcm16']=round(rms,3)
    result={'rate':RATE,'duration_seconds':len(ladder)/(RATE*FRAME),'tap_frames':end,
            'peak_pcm16':max(abs(s[0]) for s in struct.iter_unpack('<h',tap)),
            'total_strikes':sum(row['strikes'] for row in stages),'stages':stages,
            'sha256_pcm16':{'tap':sha256(tap).hexdigest(),'ladder':sha256(ladder).hexdigest(),
                            'level_matched':sha256(leveled).hexdigest()}}
    (root/'study.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
