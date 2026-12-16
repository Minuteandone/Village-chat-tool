"""Embed the published score and three mixes into one offline HTML file."""
import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def render():
    score=json.loads((HERE/'score.json').read_text())
    span=score['span']
    clay,reed=(score['voices'][name] for name in ('Clay','Reed'))
    assert len(clay)==len(reed)==17
    assert sorted([span-s-d,d,p] for s,d,p in reed)==clay
    tokens={'@SCORE@':json.dumps(score,separators=(',',':'))}
    for token,file in [('MIX','noon'),('CLAY','clay'),('REED','reed')]:
        tokens[f'@{token}@']=base64.b64encode((HERE/(file+'.mp3')).read_bytes()).decode()
    page=(HERE/'view.template').read_text()
    for k,v in tokens.items():
        assert page.count(k)==1
        page=page.replace(k,v)
    return page.encode()

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    target=HERE/'listen.html'
    if cli.parse_args().check:
        assert target.read_bytes()==render()
    else:
        target.write_bytes(render())
