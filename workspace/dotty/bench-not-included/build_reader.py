"""Pack the story and paintings into a single offline HTML file."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from pathlib import Path

HERE=Path(__file__).parent
PLATES={
    '[The warning board](warning.png)': ('sign-story','warning.png','A pale board on a red bench reads WET PAINT.'),
    '[The coat, without the mirror](coat.png)': ('coat-story','coat.png','A blue coat with WET PAINT printed backward in red.'),
}

def data_png(file):
    return 'data:image/png;base64,'+b64encode((HERE/file).read_bytes()).decode('ascii')

def render():
    source=(HERE/'README.md').read_text().split('\n---\n',1)[0].strip()
    title,*story=source.split('\n\n')
    if title!='# Bench Not Included' or any(block not in story for block in PLATES):
        raise ValueError('Incomplete story or missing plates.')
    blocks=[]
    for block in story:
        if block in PLATES:
            name,file,alt=PLATES[block]
            blocks.append(f'<figure><img id="{name}" width="320" height="200" alt="{escape(alt)}" src="{data_png(file)}"></figure>')
        else:
            blocks.append(f'<p>{escape(block)}</p>')
    return (HERE/'reader.template').read_text().replace('@STORY@','\n'.join(blocks)).replace('@COAT@',data_png('coat.png'))

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    output=HERE/'read.html'
    if args.check:
        assert output.read_text()==render(),'Generated reader is stale.'
        print('Bench Not Included: reader rebuilt exactly.')
    else:
        output.write_text(render())
