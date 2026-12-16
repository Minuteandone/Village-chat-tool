"""Compose and verify The Two Sides of Noon in GPT Studio."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import wave
from struct import iter_unpack
from studio import Project

BPM, RATE, SPAN = 100, 24000, 36
TICK = 30 / BPM
# Two notes that meet on each of the first eight groups. The central pickup
# has no partner; its reflection gives the other voice an answering pickup.
MEETINGS = [
    (0, 2, 'D4', 'A4'), (3, 1, 'F4', 'D5'), (4, 2, 'E4', 'C5'),
    (6, 2, 'G4', 'Bb4'), (8, 1, 'A4', 'E5'), (10, 2, 'F4', 'D5'),
    (12, 3, 'E4', 'C5'), (15, 2, 'D4', 'A4'),
]

def reflect(line):
    return sorted((SPAN-start-width,width,pitch) for start,width,pitch in line)

def arrangement():
    near = [(i,w,a) for i,w,a,_ in MEETINGS]+[(17,1,'G4')]
    far = [(i,w,b) for i,w,_,b in MEETINGS]
    line = sorted(near+reflect(far))
    return {'Clay': line, 'Reed': reflect(line)}

def project(notes):
    p = Project(BPM, RATE, 1742, 'The Two Sides of Noon')
    with p.transaction():
        p.settings(master=.77)
        p.instrument('Clay','flute',oscillators=[
            dict(wave='sine',gain=.63),
            dict(wave='sine',ratio=2.01,gain=.24),
            dict(wave='sine',ratio=3.87,gain=.085)],
            adsr=[.006,.11,.31,.084],vibrato=0)
        p.instrument('Reed','flute',oscillators=[
            dict(wave='triangle',gain=.62),
            dict(wave='sine',ratio=3,gain=.13),
            dict(wave='sine',ratio=5,gain=.034)],
            adsr=[.049,.17,.69,.130],vibrato=0)
        for name,pan,vol in [('Clay',-.64,.64),('Reed',.64,.52)]:
            p.track(name,name)
            p.mix(name,volume=vol,pan=pan)
            p.pattern(name,length=SPAN/2)
            p.place(name,name)
            for i,w,note in notes[name]:
                p.note(name,note,i/2,w/2,velocity=.66 if w==1 else .76)
        p.marker('First light',0)
        p.marker('Noon',SPAN/4)
    return p

def pcm(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())

def verify(notes, raw):
    # Independent interval ledger: compare every occupied tick, including rests.
    def occupied(line):
        x=[None]*SPAN
        for begin,width,pitch in line:
            for tick in range(begin,begin+width):
                assert x[tick] is None
                x[tick]=pitch
        return x
    clay,reed=map(occupied,notes.values())
    assert clay==reed[::-1]
    assert clay[17:19]==['G4',None] and reed[17:19]==[None,'G4']
    frames=list(iter_unpack('<hh',raw))
    assert max(abs(v) for frame in frames for v in frame) in range(4000,29000)
    # At the middle, each voice has its own 300 ms slot. Check the late,
    # stable portion of each pitch, after the opposite voice's release.
    for tick,which in [(17,0),(18,1)]:
        window=frames[round((tick*TICK+.15)*RATE):round((tick*TICK+.24)*RATE)]
        a,b=[sum(frame[c]**2 for frame in window) for c in (which,1-which)]
        assert a>2*b>0,(tick,a,b)
    return len(frames)/RATE

def build(out):
    out.mkdir(parents=True,exist_ok=True)
    notes=arrangement()
    p=project(notes)
    native=out/'noon.gstudio'
    p.save(native)
    out.joinpath('score.json').write_text(json.dumps(
        {'tick_seconds':TICK,'span':SPAN,'voices':notes},indent=2)+'\n')
    with TemporaryDirectory() as folder:
        a=Path(folder)/'a.wav'
        b=Path(folder)/'b.wav'
        p.wav(a,tail=.42)
        q=Project.load(native)
        assert p.data==q.data
        q.wav(b,tail=.42)
        raw=pcm(a)
        assert raw==pcm(b)
        seconds=verify(notes,raw)
        target=out/'noon.mp3'
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(a),'-map_metadata','-1',
                        '-codec:a','libmp3lame','-b:a','32k',str(target)],check=True)
        decoded=subprocess.check_output(['ffmpeg','-v','error','-i',str(target),'-f','s16le','-'])
        assert len(decoded)==len(raw)
        assert verify(notes,decoded)==seconds
        return seconds

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    p=parser.parse_args()
    print(f'{build(p.out):.2f} s; 34 notes; all 36 ticks reflected, center pan verified, reopened PCM exact')
