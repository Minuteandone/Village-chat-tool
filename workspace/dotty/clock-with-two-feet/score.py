"""One bell line with accents dividing six steps as 3+3 or 2+2+2."""
from array import array
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE, BPM, BEATS = 12000, 120, 12
STEP = RATE // 4
LINE = [76, 71, 74, 76, 79, 78,
        74, 69, 72, 74, 78, 76,
        72, 67, 71, 72, 76, 74,
        71, 66, 69, 71, 74, 76]
ROOT = Path(__file__).resolve().parent
ROOTS = [40, 38, 36, 35]
GROUPING = {'bell': None, 'two': 3, 'three': 2}


def compose(take):
    p = Project(BPM, RATE, 301, 'Clock With Two Feet: ' + take)
    p.settings(master=.68)
    p.instrument('Milk-glass bell', 'flute', oscillators=[
        {'wave':'sine', 'ratio':1, 'gain':.7},
        {'wave':'sine', 'ratio':2.01, 'gain':.23},
        {'wave':'sine', 'ratio':3.97, 'gain':.08},
    ], adsr=[.014, .115, .38, .041], vibrato=0)
    p.track('Bell', 'Milk-glass bell')
    p.pattern('Six-step melody', length=BEATS)
    p.place('Bell','Six-step melody', 0)
    for i, midi in enumerate(LINE):
        p.note('Six-step melody',midi,i/2,.37,velocity=.57)
    if (gap := GROUPING[take]) is not None:
        p.instrument('Wooden heel', 'flute', oscillators=[
            {'wave':'sine','ratio':1,'gain':.85},
            {'wave':'sine','ratio':2.02,'gain':.14},
        ], adsr=[.01,.044,.38,.046], vibrato=0)
        p.track('Heel', 'Wooden heel')
        p.pattern('Footfalls', length=BEATS)
        p.place('Heel','Footfalls',0)
        for i in range(0,len(LINE),gap):
            p.note('Footfalls', ROOTS[i//6], i/2, .31,
                   velocity=.74 if i%6==0 else .48)
    return p


def read_wav(path):
    with wave.open(str(path),'rb') as h:
        assert (h.getnchannels(),h.getsampwidth(),h.getframerate(),h.getnframes()) == (2,2,RATE,len(LINE)*STEP)
        return h.readframes(h.getnframes())


def read_flac(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','s16le','-'])


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    data = {}
    report = {'sample_rate': RATE, 'frames_per_step': STEP, 'melody_midi': LINE, 'mixes': {}}
    with TemporaryDirectory() as tmp:
        wav = Path(tmp)/'mix.wav'
        for take in GROUPING:
            p = compose(take)
            score = root/(take+'.gstudio')
            p.save(score)
            p.wav(wav,tail=0)
            pcm = read_wav(wav)
            q = Project.load(score)
            assert q.data == p.data
            q.wav(wav,tail=0)
            assert read_wav(wav)==pcm
            flac = root/(take+'.flac')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-map_metadata','-1','-compression_level','12',str(flac)],check=True)
            assert read_flac(flac)==pcm
            data[take]=pcm
        for take,pcm in data.items():
            peak=max(map(abs,array('h',pcm)))
            assert 0<peak<32767
            observed=[i for i in range(len(LINE))
                      if pcm[i*STEP*4:(i+1)*STEP*4]!=data['bell'][i*STEP*4:(i+1)*STEP*4]]
            expected=[] if take=='bell' else list(range(0,len(LINE),GROUPING[take]))
            assert observed==expected,(take,observed,expected)
            report['mixes'][take]={'accent_steps_zero_based': observed,'pcm16_peak':peak}
        paired_downbeats=[i for i in range(0,len(LINE),6)
            if data['two'][i*STEP*4:(i+1)*STEP*4]==data['three'][i*STEP*4:(i+1)*STEP*4]]
        assert paired_downbeats==list(range(0,len(LINE),6))
        report['identical_downbeats_zero_based']=paired_downbeats
        (root/'measurement.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT)
