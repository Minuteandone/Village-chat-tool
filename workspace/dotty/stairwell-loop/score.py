"""Editable GPT Studio scores for a staircase that returns to its opening sound."""
import json
from math import pi, sin
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave
from studio import Project

RATE, BPM, STEPS = 12000, 120, 13
BLOCK = RATE // 2
ROOT = Path(__file__).resolve().parent

def notes(slot, stacked=True):
    if not stacked:
        return [(60 + slot, .72)]
    # A fixed register window; each different pitch class samples three octaves.
    return [(36 + i, round(.68 * sin(pi * i / 36) ** 2, 9))
            for i in range(slot % 12, 36, 12) if i]

def compose(name):
    p = Project(BPM, RATE, 4208, 'Stairwell Loop: '+name)
    p.settings(master=.72)
    p.instrument('Glass rail','flute',oscillators=[
        {'wave':'sine','ratio':1,'gain':.83},
        {'wave':'sine','ratio':2,'gain':.11}],adsr=[.024,.055,.58,.054],vibrato=0)
    p.track('Rail','Glass rail')
    p.pattern('Steps',length=STEPS)
    p.place('Rail','Steps',0)
    for k in range(STEPS):
        slot = -k if name == 'down' else k
        for pitch,velocity in notes(slot,name != 'plain'):
            p.note('Steps',pitch,k,.7,velocity=velocity)
    return p

def read(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getnframes())==(RATE,2,2,STEPS*BLOCK)
        return f.readframes(f.getnframes())

def build(root):
    root.mkdir(parents=True,exist_ok=True)
    report={'sample_rate':RATE,'frames_per_step':BLOCK,'steps':STEPS,'duration_seconds':STEPS/2,'takes':{}}
    with TemporaryDirectory() as tmp:
        wav=Path(tmp)/'take.wav'
        for name in ('up','down','plain'):
            p=compose(name)
            score=root/(name+'.gstudio')
            p.save(score)
            p.wav(wav,tail=0)
            pcm=read(wav)
            q=Project.load(score)
            assert q.data==p.data
            q.wav(wav,tail=0)
            assert pcm==read(wav)
            flac=root/(name+'.flac')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-map_metadata','-1','-compression_level','12',str(flac)],check=True)
            assert subprocess.check_output(['ffmpeg','-v','error','-i',str(flac),'-f','s16le','-'])==pcm
            blocks=[pcm[i*BLOCK*4:(i+1)*BLOCK*4] for i in range(STEPS)]
            peaks=[max(abs(x) for x, in struct.iter_unpack('<h',b)) for b in blocks]
            assert all(0<x<32767 for x in peaks)
            assert all(a!=b for a,b in zip(blocks,blocks[1:]))
            assert (blocks[0]==blocks[-1]) == (name!='plain')
            report['takes'][name]={'first_last_identical':blocks[0]==blocks[-1],'pcm16_peaks':peaks,
              'score': [notes(-k if name=='down' else k,name!='plain') for k in range(STEPS)]}
            if name=='up':
                ascending=blocks
            if name=='down':
                assert blocks == ascending[::-1]
    report['descending_is_ascending_in_reverse_block_order']=True
    (root/'measurement.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
