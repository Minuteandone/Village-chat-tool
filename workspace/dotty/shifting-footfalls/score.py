"""Build the editable scores and lossless mixes for Shifting Footfalls."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE, BPM, BEATS = 12000, 200, 24
PULSE = RATE*60//BPM
PHRASES = (
    ('D5','E5','A5','G5','F5','A5','C6','A5'),
    ('D5','F5','A5','Bb5','G5','A5','E5','G5'),
    ('F5','A5','D6','C6','Bb5','G5','E5','D5'),
)
ACCENTS = {'bare': (), '332': (0,3,6), '233': (0,2,5)}

def compose(label):
    p = Project(BPM,RATE,2744,'Shifting Footfalls: '+label)
    with p.transaction():
        p.settings(master=.82)
        p.instrument('Pocket bell','flute',oscillators=[
            {'wave':'sine','ratio':1,'gain':.66},
            {'wave':'sine','ratio':2.01,'gain':.18},
            {'wave':'sine','ratio':3.52,'gain':.075}],
            adsr=[.007,.065,.16,.046],vibrato=0)
        p.instrument('Step','flute',oscillators=[
            {'wave':'sine','ratio':1,'gain':.8},
            {'wave':'sine','ratio':1.53,'gain':.21},
            {'wave':'sine','ratio':2.16,'gain':.12}],
            adsr=[.002,.027,.02,.028],vibrato=0)
        for track,pan in [('Pocket bell',-.13),('Step',.13)]:
            p.track(track,track)
            p.mix(track,volume=1,pan=pan)
            p.pattern(track,length=BEATS)
            p.place(track,track,0)
        for n,note in enumerate(sum(PHRASES,())):
            p.note('Pocket bell',note,n,.66,velocity=.72)
        for start in range(0,BEATS,8):
            for n in ACCENTS[label]:
                p.note('Step','D2',start+n,.20,velocity=.94)
    return p

def read(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        assert f.getnframes()==PULSE*BEATS
        return f.readframes(f.getnframes())

def build(root):
    root.mkdir(exist_ok=True,parents=True)
    pcm={}
    with TemporaryDirectory() as tmp:
        wav=Path(tmp)/'take.wav'
        for name in ACCENTS:
            p=compose(name)
            path=root/(name+'.gstudio')
            p.save(path)
            p.wav(wav,tail=0)
            pcm[name]=read(wav)
            q=Project.load(path)
            assert q.data==p.data
            q.wav(wav,tail=0)
            assert read(wav)==pcm[name]
            flac=root/(name+'.flac')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-map_metadata','-1',
                            '-compression_level','12',str(flac)],check=True)
            assert subprocess.check_output(['ffmpeg','-v','error','-i',str(flac),
                                            '-f','s16le','-'])==pcm[name]
    def changed(a,b):
        return [i for i in range(BEATS)
                if a[i*PULSE*4:(i+1)*PULSE*4]!=b[i*PULSE*4:(i+1)*PULSE*4]]
    actual={}
    for name, slots in ACCENTS.items():
        actual[name]=changed(pcm['bare'],pcm[name])
        assert actual[name]==[i for i in range(BEATS) if i%8 in slots]
    difference=changed(pcm['332'],pcm['233'])
    assert difference==[i for i in range(BEATS) if i%8 in (2,3,5,6)]
    peak=max(abs(x[0]) for take in pcm.values() for x in struct.iter_unpack('<h',take))
    assert peak<32767
    result={'duration_seconds':BEATS*PULSE/RATE,'samples_per_pulse':PULSE,'sample_rate':RATE,
            'frames':BEATS*PULSE,'tune':PHRASES,'changed_pulses_zero_based':actual,
            'where_accented_versions_differ':difference,'peak_pcm16':peak,
            'sha256_pcm16':{k:hashlib.sha256(v).hexdigest() for k,v in pcm.items()}}
    (root/'measurement.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='tune'})

if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
