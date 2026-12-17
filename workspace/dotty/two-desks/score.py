"""GPT Studio score: two desks trade who plays each phrase."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,struct,subprocess,sys,wave
from studio import Project

RATE, BPM=16000,120
BARS=(
    ([(0,"D5",.5,.80),(.75,"F5",.4,.66),(1.5,"A5",.66,.74),(2.5,"E5",.85,.78)],
     [(0,"D3",.8,.73),(1,"A3",.7,.60),(2,"C4",.8,.68),(3,"A3",.45,.57)]),
    ([(0,"F5",.58,.76),(.75,"G5",.45,.65),(1.5,"B5",.65,.80),(2.5,"A5",.84,.72)],
     [(0,"G3",.8,.75),(1,"D4",.57,.61),(2,"F4",.6,.62),(3,"D4",.48,.61)]),
    ([(0,"E5",.53,.77),(.75,"G5",.44,.72),(1.5,"C6",.65,.75),(2.5,"A5",.43,.68),(3,"G5",.49,.62)],
     [(0,"A3",.7,.73),(1,"E4",.58,.61),(2,"G4",.65,.64),(3,"E4",.45,.61)]),
    ([(0,"F5",.6,.73),(.75,"E5",.43,.69),(1.5,"C5",.60,.68),(2.5,"D5",.95,.83)],
     [(0,"D3",.8,.74),(1,"C4",.62,.67),(2,"A3",.55,.60),(2.75,"D3",.75,.75)]),
)
SWAP=(1,3)

def score(travel):
    p=Project(BPM,RATE,1907,"The Melody Between Two Desks")
    with p.transaction():
        p.settings(master=.94)
        p.instrument("Porcelain key","flute",oscillators=[
            {"wave":"sine","ratio":1,"gain":.66},{"wave":"sine","ratio":2,"gain":.19},
            {"wave":"sine","ratio":3,"gain":.08}],adsr=[.008,.16,.39,.09],vibrato=0)
        p.instrument("Soft wooden key","flute",oscillators=[
            {"wave":"sine","ratio":1,"gain":.74},{"wave":"sine","ratio":2,"gain":.17},
            {"wave":"sine","ratio":4,"gain":.04}],adsr=[.018,.11,.43,.10],vibrato=0)
        for j,timbre in enumerate(("Porcelain key","Soft wooden key")):
            for k,side in enumerate(("Left","Right")):
                name=f"{side}: {timbre}"
                p.track(name,timbre)
                p.mix(name,volume=(1.60,1.76)[j],pan=(-1,1)[k])
        for i,bar in enumerate(BARS):
            p.marker(f"Phrase {i+1}",i*4)
            for j,notes in enumerate(bar):
                side=("Left","Right")[j ^ int(travel and i in SWAP)]
                timbre=("Porcelain key","Soft wooden key")[j]
                pattern=f"Phrase {i+1}, {timbre}"
                p.pattern(pattern,length=4)
                p.place(f"{side}: {timbre}",pattern,i*4)
                for t,n,d,v in notes:
                    p.note(pattern,n,t,d,velocity=v)
    return p

def read_wav(path):
    with wave.open(str(path),"rb") as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(RATE,2,2)
        return f.readframes(f.getnframes())

def lossless(wav,flac):
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1",
                    "-compression_level","12",str(flac)],check=True)
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(flac),"-f","s16le","-"])

def record(root,temp,label,travel):
    p=score(travel);project=root/(label+".gstudio");p.save(project)
    wav=temp/(label+".wav");p.wav(wav,tail=.25)
    original=read_wav(wav)
    q=Project.load(project)
    assert q.data==p.data
    q.wav(wav,tail=.25)
    assert original==read_wav(wav)
    assert original==lossless(wav,root/(label+".flac"))
    return list(struct.iter_unpack("<hh",original))

def build(root):
    root.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as directory:
        temp=Path(directory)
        fixed=record(root,temp,"stay",False)
        moving=record(root,temp,"trade",True)
        assert len(fixed)==len(moving)==132000
        barlen=2*RATE
        max_pan_error=0
        max_mono_error=0
        different=0
        mono=bytearray()
        for i,((l,r),(p,q)) in enumerate(zip(fixed,moving)):
            want=(r,l) if i//barlen in SWAP else (l,r)
            max_pan_error=max(max_pan_error,abs(want[0]-p),abs(want[1]-q))
            max_mono_error=max(max_mono_error,abs(l+r-p-q))
            different+=(l,r)!=(p,q)
            mono.extend(struct.pack("<h",round((l+r)/2)))
        assert max_pan_error==max_mono_error==0 and different>20000,(max_pan_error,max_mono_error,different)
        mono_wav=temp/"mono.wav"
        with wave.open(str(mono_wav),"wb") as f:
            f.setparams((1,2,RATE,0,"NONE","not compressed"))
            f.writeframes(mono)
        assert lossless(mono_wav,root/"sum.flac")==mono
    note_count=sum(len(voice) for bar in BARS for voice in bar)
    result={"rate":RATE,"frames":len(fixed),"duration_seconds":len(fixed)/RATE,
            "note_count":note_count,"swap_phrases":[2,4],"cue_seconds":[0,2,4,6],
            "max_swapped_channel_error":max_pan_error,"max_stereo_sum_error":max_mono_error,
            "different_stereo_frames":different,"mono_pcm_sha256":hashlib.sha256(mono).hexdigest(),
            "score":[[[list(n) for n in voice] for voice in bar] for bar in BARS]}
    (root/"measurement.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k!="score"})

if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
