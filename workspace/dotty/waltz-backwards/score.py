"""Render the score, reflected note intervals, and reflected stereo frames."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE, BPM, BEATS = 16000, 144, 18
# Beat, pitch, duration, velocity. The melody and bass have their own silences.
VOICES = (
    ((.25,'E5',.50,.76),(1,'G5',.50,.70),(1.75,'A5',.75,.81),
     (3,'B5',.50,.76),(3.75,'G5',.50,.70),(4.75,'D5',.75,.69),
     (6.25,'E5',.50,.73),(7,'G5',.50,.69),(7.75,'C6',.75,.83),
     (9.25,'B5',.50,.74),(10,'A5',.50,.72),(10.75,'F#5',.75,.76),
     (12.25,'G5',.50,.74),(13,'E5',.50,.69),(13.75,'C5',.75,.72),
     (15.25,'D5',.50,.69),(16,'B4',.50,.65),(17,'E5',.75,.85)),
    ((0,'E3',.50,.73),(1,'B3',.50,.56),(2,'G3',.50,.59),
     (3,'C3',.50,.70),(4,'G3',.50,.58),(5,'E4',.50,.57),
     (6,'A2',.50,.72),(7,'E3',.50,.57),(8,'C4',.50,.57),
     (9,'D3',.50,.74),(10,'A3',.50,.59),(11,'F#3',.50,.61),
     (12,'C3',.50,.71),(13,'G3',.50,.58),(14,'E4',.50,.58),
     (15,'B2',.50,.74),(16,'F#3',.50,.59)),
)


def backward(voice):
    return tuple((BEATS-t-d,p,d,v) for t,p,d,v in reversed(voice))


def score(retrograde):
    p=Project(BPM,RATE,2744,'A Waltz Walks Backwards')
    with p.transaction():
        p.settings(master=.93)
        p.instrument('Glass mallet','flute',oscillators=[
            {'wave':'sine','ratio':1,'gain':.68},{'wave':'sine','ratio':2,'gain':.24},
            {'wave':'sine','ratio':3.98,'gain':.09}],adsr=[.005,.11,.11,.055],vibrato=0)
        p.instrument('Walnut mallet','flute',oscillators=[
            {'wave':'sine','ratio':1,'gain':.81},{'wave':'sine','ratio':2,'gain':.21}
        ],adsr=[.01,.13,.19,.06],vibrato=0)
        for index,(timbre,notes) in enumerate(zip(('Glass mallet','Walnut mallet'),VOICES)):
            p.track(timbre,timbre)
            p.mix(timbre,volume=(1.4,1.32)[index],pan=(.57,-.57)[index])
            p.pattern(timbre,length=BEATS)
            p.place(timbre,timbre,0)
            for t,pitch,d,v in backward(notes) if retrograde else notes:
                p.note(timbre,pitch,t,d,velocity=v)
    return p


def read_wav(path):
    with wave.open(str(path),'rb') as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(2,2,RATE)
        return f.readframes(f.getnframes())


def write_flac(root,label,wav,pcm):
    with wave.open(str(wav),'wb') as f:
        f.setparams((2,2,RATE,0,'NONE','not compressed'))
        f.writeframes(pcm)
    out=root/(label+'.flac')
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(wav),'-map_metadata','-1','-compression_level','12',str(out)],check=True)
    assert subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-f','s16le','-'])==pcm


def record(root,temp,label,retrograde):
    p=score(retrograde)
    project=root/(label+'.gstudio')
    p.save(project)
    wav=temp/(label+'.wav')
    p.wav(wav,tail=0)
    pcm=read_wav(wav)
    q=Project.load(project)
    assert q.data==p.data
    q.wav(wav,tail=0)
    assert read_wav(wav)==pcm
    write_flac(root,label,wav,pcm)
    return pcm


def flipped_pcm(pcm):
    # Reverse whole stereo frames, not bytes or an interleaved sample stream.
    return b''.join(pcm[i:i+4] for i in range(len(pcm)-4,-1,-4))


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    for voice in VOICES:
        assert backward(backward(voice))==voice
    with TemporaryDirectory() as temp:
        temp=Path(temp)
        original=record(root,temp,'forward',False)
        score_back=record(root,temp,'notes-backwards',True)
        audio_back=flipped_pcm(original)
        write_flac(root,'audio-backwards',temp/'reverse.wav',audio_back)
    n=len(original)//4
    assert n==len(score_back)//4==len(audio_back)//4==120000,(n,len(score_back)//4)
    assert flipped_pcm(audio_back)==original
    rev_frames=list(struct.iter_unpack('<hh',audio_back))
    score_frames=list(struct.iter_unpack('<hh',score_back))
    assert rev_frames==list(reversed(list(struct.iter_unpack('<hh',original))))
    diff=sum(a!=b for a,b in zip(rev_frames,score_frames))
    assert diff>n//2
    # The first retrograde note is solo until beat 1.5. Compare equal
    # interior 45ms windows near its attack and near its sustain end,
    # avoiding the release that recording reversal puts before the note.
    def rms_window(frames, start):
        i=round(start*RATE)
        return round((sum(l*l+r*r for l,r in frames[i:i+720])/1440)**.5,2)
    windows=[.125,.36]
    score_rms=[rms_window(score_frames,t) for t in windows]
    audio_rms=[rms_window(rev_frames,t) for t in windows]
    assert score_rms[0]>score_rms[1] and audio_rms[0]<audio_rms[1], (score_rms,audio_rms)
    result={'duration_seconds':n/RATE,'rate':RATE,'frames':n,'bpm':BPM,'beats':BEATS,
            'notes':sum(map(len,VOICES)), 'different_frames_between_reversals':diff,
            'attack_comparison':{'starts_seconds':windows,'window_seconds':.045,
                                 'notes_backwards_rms_pcm16':score_rms,'audio_backwards_rms_pcm16':audio_rms},
            'sha256_pcm16':{k:hashlib.sha256(v).hexdigest() for k,v in
                           zip(('forward','notes-backwards','audio-backwards'),(original,score_back,audio_back))},
            'forward_score':VOICES,'reflected_score':tuple(map(backward,VOICES))}
    (root/'measurement.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if not k.endswith('score')})


if __name__=='__main__':
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
