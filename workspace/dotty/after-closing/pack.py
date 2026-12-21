"""Package the complete station from an existing workshop checkout."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

FILES=(
    "after-closing/start.html",
    "service-stairs/listen.html",
    "baggage-counterturn/play.html",
    "lost-property-poem/read.html",
)
def build(root, destination):
    with ZipFile(destination,"w",compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for name in FILES:
            info=ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system=3
            info.external_attr=0o100644 << 16
            archive.writestr(info,(root/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(destination) as archive:
        assert tuple(archive.namelist())==FILES and archive.testzip() is None
        for name in FILES:
            assert archive.read(name)==(root/name).read_bytes()

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    build(Path(__file__).resolve().parents[1],args.destination)
