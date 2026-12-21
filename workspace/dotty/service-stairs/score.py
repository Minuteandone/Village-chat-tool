"""The Bell Takes the Service Stairs: two rounds meet at opening and landing."""
from array import array
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import wave

from studio import Project

RATE, BPM, STEPS = 12000, 120, 64
SAMPLE_STEP = RATE // 4
LENGTH = STEPS / 2
LONG = [50, 53, 55, 57, 55, 53, 48, 50]
SHORT = [74, 69, 72, 77, 76, 72, 69, 65, 74]


def compose():
    score = Project(BPM, RATE, 619, "The Bell Takes the Service Stairs")
    score.settings(master=.81)
    score.instrument("Maple box", "flute", vibrato=0, adsr=[.012,.055,.33,.041], oscillators=[
        {"wave":"sine","ratio":1,"gain":.8}, {"wave":"sine","ratio":2.008,"gain":.17}])
    score.instrument("Stair bell", "flute", vibrato=0, adsr=[.007,.108,.26,.08], oscillators=[
        {"wave":"sine","ratio":1,"gain":.68}, {"wave":"sine","ratio":2.01,"gain":.22},
        {"wave":"sine","ratio":3.995,"gain":.1}])
    for track in ("Maple box", "Stair bell"):
        score.track(track, track)
        score.pattern(track, length=LENGTH)
        score.place(track,track,0)
    for n, root in enumerate(LONG):
        tick=8*n
        score.note("Maple box", root, tick/2, .46, velocity=.62)
        if n < 7:
            for off, interval, velocity in [(2,12,.19),(3,7,.25),(6,12,.16)]:
                score.note("Maple box",root+interval,(tick+off)/2,.24,velocity=velocity)
        else:
            for interval,velocity in [(7,.25),(12,.27),(15,.17)]:
                score.note("Maple box",root+interval,tick/2,1.7,velocity=velocity)
    for n, pitch in enumerate(SHORT):
        tick=7*n
        score.note("Stair bell",pitch,tick/2,1.2 if n==8 else .50,velocity=.54)
        if n < 8:
            for off, delta, velocity in [(1,-12,.16),(3,-5,.18),(5,0,.12)]:
                score.note("Stair bell",pitch+delta,(tick+off)/2,.30,velocity=velocity)
        else:
            score.note("Stair bell",pitch+7,tick/2,.95,velocity=.23)
    return score


def pcm(path):
    with wave.open(str(path),"rb") as source:
        assert (source.getframerate(),source.getsampwidth(),source.getnchannels(),source.getnframes()) == (RATE,2,2,STEPS*SAMPLE_STEP)
        return source.readframes(source.getnframes())


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    p=compose()
    project=out/"service-stairs.gstudio"
    music=out/"service-stairs.flac"
    p.save(project)
    with TemporaryDirectory() as temp:
        wav=Path(temp)/"mix.wav"
        p.wav(wav,tail=0)
        original=pcm(wav)
        reopened=Project.load(project)
        assert reopened.data==p.data
        reopened.wav(wav,tail=0)
        assert pcm(wav)==original
        subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-map_metadata","-1","-compression_level","12",str(music)],check=True)
        assert subprocess.check_output(["ffmpeg","-v","error","-i",str(music),"-f","s16le","-"])==original
    peak=max(map(abs,array("h",original)))
    assert 0<peak<32767
    def accented(track):
        notes=reopened.data["patterns"][track]["notes"]
        return [round(note["at"]*2) for note in notes if note["velocity"]>=.5]
    box=accented("Maple box"); bell=accented("Stair bell")
    assert box==list(range(0,57,8)) and bell==list(range(0,57,7))
    assert not any(original[-RATE*2:]), "last half second should be silent"
    overlap=[a for a in box if any(a==b for b in bell)]
    assert overlap==[0,56]
    data={"sample_rate_hz":RATE,"eighth_note_seconds":.25,"total_samples_per_channel":STEPS*SAMPLE_STEP,
          "pcm16_peak":peak,"box_accents":box,"bell_accents":bell,"shared_accents":overlap,
          "shared_accent_frames":[i*SAMPLE_STEP for i in overlap],
          "note":"Only primary attacks are counted; quiet accompaniment can overlap at other steps."}
    (out/"cues.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps(data))


if __name__=="__main__":
    build(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
