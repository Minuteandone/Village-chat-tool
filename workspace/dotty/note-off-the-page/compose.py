"""Render and check three spectra with GPT Studio."""
from array import array
from math import gcd, pi, sin, cos, sqrt
from functools import reduce
from pathlib import Path
import json, subprocess, wave
from studio import Project

SR=22000
BASE=110
CASES={"root":(1,), "no-root":(3,4,5), "even-only":(2,4,6)}
OUT=Path(__file__).resolve().parent

def make(name, ratios):
    p=Project(60,SR,410,name)
    p.instrument("Sine rack","marimba",oscillators=[
        {"wave":"sine","gain":1/sqrt(len(ratios)),"ratio":r} for r in ratios
    ],adsr=[.03,.02,1,.10])
    p.track("Tone","Sine rack")
    p.melody("Tone","A2:1.4",name="Sustain")
    p.mix("Tone",volume=.4)
    return p

def measure(samples, freq):
    n=len(samples)
    step=2*pi*freq/SR
    re=sum(y*cos(i*step) for i,y in enumerate(samples))
    im=sum(y*sin(i*step) for i,y in enumerate(samples))
    return 2*sqrt(re*re+im*im)/n

def main():
    result={}
    for name,ratios in CASES.items():
        p=make(name,ratios)
        fp=OUT/(name+".gstudio")
        pcm=OUT/(name+".wav")
        lossless=OUT/(name+".flac")
        p.save(fp)
        restored=Project.load(fp)
        original=p.render()
        assert restored.render().tobytes()==original.tobytes()
        restored.wav(pcm)
        with wave.open(str(pcm),"rb") as w:
            assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(SR,2,2)
            raw=w.readframes(w.getnframes())
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(pcm),str(lossless)],check=True)
        decoded=subprocess.check_output(["ffmpeg","-v","error","-i",str(lossless),"-f","s16le","-"])
        assert decoded==raw
        data=array("h");data.frombytes(raw)
        x=list(data[int(.2*SR)*2:int(1.2*SR)*2:2])
        assert len(x)==SR
        amplitudes={str(BASE*i):round(measure(x,BASE*i),4) for i in range(1,7)}
        for i in range(1,7):
            assert amplitudes[str(BASE*i)]>300 if i in ratios else amplitudes[str(BASE*i)]<1
        period=SR//(BASE*reduce(gcd,ratios))
        def lag_error(lag):
            return max(abs(a-b) for a,b in zip(x,x[lag:]))
        assert lag_error(period)<=1
        assert lag_error(period//2)>300
        rms=sqrt(sum(y*y for y in x)/len(x))
        result[name]={"frequencies_hz":[BASE*i for i in ratios],"period_samples":period,
                      "pcm_amplitudes":amplitudes,"max_period_error_pcm":lag_error(period),
                      "max_half_period_error_pcm":lag_error(period//2),"steady_rms_pcm":round(rms,2),
                      "frames":len(data)//2}
        pcm.unlink()
    levels=[x["steady_rms_pcm"] for x in result.values()]
    assert max(levels)/min(levels)<1.01
    (OUT/"measurements.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
