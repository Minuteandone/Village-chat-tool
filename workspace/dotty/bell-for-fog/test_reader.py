from pathlib import Path
from html import unescape
import base64, json, re

root=Path(__file__).resolve().parent
s=(root/"read.html").read_text()
story=s.split('<article aria-label="Story">')[1].split("</article>")[0]
paragraphs=[unescape(p) for p in re.findall(r"<p>(.*?)</p>",story)]
assert paragraphs==(root/"story.md").read_text().strip().split("\n\n")[1:]
img=re.findall(r'src="data:image/png;base64,([^"]+)"',s)
assert [base64.b64decode(i,validate=True) for i in img]==[(root/(n+".png")).read_bytes() for n in ("saucer","saucer","boot")]
mask=re.search(r'<path d="([^"]+)"',s)[1]
cells=[(x+i,y) for x,y,w in (map(int,z) for z in re.findall(r"M(\d+) (\d+)\.5h(\d+)",mask)) for i in range(w)]
assert len(cells)==1907 and sorted(cells)==sorted(map(tuple,json.loads((root/"change-mask.json").read_text())["cells"]))
assert s.index("<details>")>s.index("</article>") and "id=\"mask\" viewBox=\"0 0 360 224\" aria-hidden=\"true\" hidden" in s
print("Seven exact paragraphs, three PNG embeds, and all 1,907 mask pixels checked.")
