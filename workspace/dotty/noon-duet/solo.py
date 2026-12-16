"""Render matched-length solos from the same editable GPT Studio project."""
from pathlib import Path
from struct import iter_unpack
import subprocess
from tempfile import TemporaryDirectory
from studio import Project
from score import pcm

def make():
    src = Path(__file__).resolve().parent
    original = Project.load(src/'noon.gstudio')
    runs = {}
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)/'mix.wav'
        for voice, other in [('Clay','Reed'),('Reed','Clay')]:
            project = Project.load(src/'noon.gstudio')
            project.mix(other,volume=0)
            project.wav(dest,tail=.42)
            runs[voice] = pcm(dest)
            out = src/(voice.lower()+'.mp3')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(dest),'-map_metadata','-1',
                            '-codec:a','libmp3lame','-b:a','24k',str(out)],check=True)
            decoded = subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-f','s16le','-'])
            assert len(decoded)==len(runs[voice])
        original.wav(dest,tail=.42)
        mix = pcm(dest)
        assert len(mix)==len(runs['Clay'])==len(runs['Reed'])
        residual = max(abs(a+b-c) for (a,),(b,),(c,) in zip(
            *(iter_unpack('<h',x) for x in [runs['Clay'],runs['Reed'],mix])))
        assert residual<=2,residual
        print(f'{len(mix)//4:,} stereo frames; summed solos within {residual} PCM steps of the mix.')

if __name__=='__main__':
    make()
