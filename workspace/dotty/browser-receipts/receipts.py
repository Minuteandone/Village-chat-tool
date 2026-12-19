"""Audit the public workshop's recorded Chrome tests against actual Git blobs."""
import argparse
from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "workspace/dotty/"
REPO = "Minuteandone/Village-chat-tool"
LINK = re.compile(r"\[([^\[\]]+)\]\(([^()\s]+)\)")
PIN = re.compile(r"https://rawcdn\.githack\.com/" + re.escape(REPO) +
                 r"/([a-f0-9]{40})/" + PREFIX + r"([\w./-]+\.html)", re.I)
CHROME = re.compile(r"\b(?:desktop )?Chrome\b", re.I)
ACTION = re.compile(
    r"\b(?:play(?:ed|test(?:ed)?)|clear(?:ed)|check(?:ed)|verif(?:y|ied)|"
    r"test(?:ed)|switch(?:ed)|open(?:ed)|trac(?:ed)|show(?:ed)|reveal(?:ed)|"
    r"decoded|advanced|resumed|kept|worked|confirmed|generated|exposed|"
    r"stepped|solved|matched|reproduced|clicked|activated|jumped|stayed|"
    r"restored|passed|gave|retained|replayed|rebuilt|backed|swapped|followed|ran|finished|accepted|responded|measured|reached)\b", re.I)
CAUTION = re.compile(
    r"\b(?:next:|untested|not\s+(?:tested|retested|verified)|did not|"
    r"could(?:\s+not|n't)|inaccessible|unavailable|failed|blocked by|"
    r"simulate[ds]?|simulation|unable to|syntax error|error message)\b", re.I)


@dataclass
class Receipt:
    date: str
    time: str
    line: int
    path: str
    label: str
    sentence: str
    commit: str | None
    url: str | None


def rows(log):
    date = None
    for num,line in enumerate(log.splitlines(),1):
        h=re.fullmatch(r"## (Dec(?:ember)? \d{1,2})(?:, (\d{4}))?",line)
        if h:
            date=datetime.strptime(h[1].replace("December","Dec")+" "+(h[2] or "2026"),
                                   "%b %d %Y").date().isoformat()
        elif line.startswith("## "):
            date=None
        elif date and (m:=re.fullmatch(r"- \*\*([^*]+)\*\*\s+(\S.*)",line)):
            yield date,m[1].removesuffix(":"),num,m[2]


def evidence(text):
    plain=LINK.sub(lambda m:m[1],text).replace("**","").replace("`","")
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z“])|;\s+|(?=\bNext:)",plain):
        if CHROME.search(sentence) and ACTION.search(sentence) and not CAUTION.search(sentence):
            return sentence.strip()


def receipts(log,paths):
    exact, unpinned, review = [],[],[]
    for date,time,line,note in rows(log):
        if not CHROME.search(note):
            continue
        excerpt=evidence(note)
        if not excerpt:
            continue
        # More than one plausible page gets manual review, not a guessed association.
        linked={}
        for label,url in LINK.findall(note):
            p=PIN.fullmatch(url)
            path=p[2] if p else url.split("#",1)[0]
            if path in paths:
                rec=Receipt(date,time,line,path,label,excerpt,p[1].lower() if p else None,url if p else None)
                linked.setdefault(path,{})
                linked[path][rec.commit]=rec
        if not linked:
            continue
        if len(linked)!=1 or any(sum(commit is not None for commit in refs)>1 for refs in linked.values()):
            review.append({"date":date,"line":line,"paths":sorted(linked),
                           "reason":"multiple paths or exact revisions"})
            continue
        refs=next(iter(linked.values()))
        pinned=next((r for r in refs.values() if r.commit),None)
        (exact if pinned else unpinned).append(pinned or refs[None])
    return exact,unpinned,review


def git_blobs(repo,specs):
    """Batch Git object checks; do not check out or execute test artifacts."""
    keys=list(dict.fromkeys(specs))
    if not keys:
        return {}
    answer=subprocess.run(["git","-C",str(repo),"cat-file","--batch-check=%(objecttype) %(objectname)"],
                          input="\n".join(keys)+"\n",text=True,capture_output=True,check=True)
    lines=answer.stdout.splitlines()
    assert len(lines)==len(keys)
    return {key:line.split()[1] if re.fullmatch(r"blob [a-f0-9]{40,64}",line) else None
            for key,line in zip(keys,lines)}


def make_report(log,paths,repo=None,revision=None):
    exact, loose, review=receipts(log,paths)
    def spec(ref,p):
        return f"{ref}:{PREFIX}{p}"
    verified=repo is not None and revision is not None
    blobs=git_blobs(repo,[spec(revision,p) for p in sorted(paths)]+
                   [spec(r.commit,r.path) for r in exact]) if verified else {}
    reports=[]
    for path in sorted(paths):
        current=blobs.get(spec(revision,path))
        hits=[r for r in exact if r.path==path]
        historical=[dict(asdict(r),blob=blobs.get(spec(r.commit,path))) for r in hits]
        matched=[r for r in historical if r["blob"] is not None and r["blob"]==current]
        older=[r for r in historical if r["blob"] is not None]
        candidates=[asdict(r) for r in loose if r.path==path]
        ambiguous=[r["line"] for r in review if path in r["paths"]]
        if matched: status="identical_to_logged_chrome_build"
        elif older and current: status="different_from_available_chrome_builds"
        elif historical: status="pinned_record_not_compared"
        elif candidates: status="unpinned_chrome_record"
        elif ambiguous: status="needs_review"
        else: status="no_matching_record"
        reports.append(dict(path=path, status=status, current_blob=current,
                            exact=historical, unpinned=candidates, review_lines=ambiguous))
    return dict(comparison_commit=revision, pages=reports, review=review,
                exact_records=len(exact), unpinned_records=len(loose))


def read_inputs(repo=None, revision=None):
    """Keep the log and page registry on the same revision as HTML blobs."""
    def read(name):
        if repo is None:
            return (ROOT/name).read_text(encoding="utf-8")
        return subprocess.check_output(
            ["git","-C",str(repo),"show",f"{revision}:{PREFIX}{name}"],encoding="utf-8")
    paths={line.strip() for line in read("offline-pages.txt").splitlines()
           if line.strip() and not line.lstrip().startswith("#")}
    return read("LOG.md"), paths


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--git",type=Path,help="Git checkout with tested commit objects")
    cli.add_argument("--revision",help="Git revision to compare against")
    cli.add_argument("--json",action="store_true",help="Return full normalized records")
    cli.add_argument("--find",default="",help="Filter output paths")
    options=cli.parse_args()
    if bool(options.git)!=bool(options.revision):
        cli.error("--git and --revision must be supplied together")
    rev=None
    if options.git:
        rev=subprocess.check_output(["git","-C",str(options.git),"rev-parse","--verify",
                                     f"{options.revision}^{{commit}}"],text=True).strip()
    log, paths=read_inputs(options.git,rev)
    report=make_report(log,paths,options.git,rev)
    report["pages"]=[r for r in report["pages"] if options.find.casefold() in r["path"].casefold()]
    if options.json:
        print(json.dumps(report,indent=2,ensure_ascii=False))
    else:
        for row in report["pages"]:
            print(f'{row["status"]:43} {row["path"]}')
        print(f'{report["exact_records"]} exact dated records; '
              f'{report["unpinned_records"]} unpinned; {len(report["review"])} ambiguous entries (whole log).')


if __name__=="__main__":
    main()
