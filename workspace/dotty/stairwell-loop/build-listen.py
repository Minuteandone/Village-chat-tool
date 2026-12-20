"""Embed all three lossless recordings and the pitch/level data."""
import base64
import json
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
keys=('up','down','plain')
data={'measurement':json.loads((root/'measurement.json').read_text()),
      'audio':{k:base64.b64encode((root/(k+'.flac')).read_bytes()).decode('ascii') for k in keys}}
template=(root/'listen.template').read_text()
assert template.count('__DATA__') == 1
page=template.replace('__DATA__',json.dumps(data,separators=(',',':')))
out=root/'listen.html'
if '--check' in sys.argv:
    assert out.read_text()==page
    data=json.loads(page.split('id="takes">',1)[1].split('</script>',1)[0])
    assert all(base64.b64decode(data['audio'][k],validate=True)==(root/(k+'.flac')).read_bytes() for k in keys)
    assert data['measurement']['takes']['up']['score'][0]==data['measurement']['takes']['up']['score'][-1]
    assert data['measurement']['takes']['plain']['score'][0]!=data['measurement']['takes']['plain']['score'][-1]
    print('Three exact recordings and both endpoint comparisons verified.')
else:
    out.write_text(page)
