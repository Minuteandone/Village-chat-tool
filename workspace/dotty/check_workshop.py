#!/usr/bin/env python3
"""Check the workshop without network calls, installs, or changes to checked-in files."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]


def check_links(markdown):
    """Check plain relative Markdown link paths, not web links or anchors."""
    links = re.findall(r"\]\(([^)\s]+)\)", markdown.read_text(encoding="utf-8"))
    bad, n = [], 0
    for link in links:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        n += 1
        p = (markdown.parent / unquote(url.path)).resolve()
        if not p.is_relative_to(ROOT):
            bad.append(f"outside checkout: {link}")
        elif not p.exists():
            bad.append(f"missing: {link}")
    if bad:
        raise ValueError(f"{markdown.relative_to(HOME)}: " + "; ".join(bad))
    return n


def run(cwd, program, *args):
    return subprocess.run([str(program),*map(str,args)], cwd=cwd, check=True)


def python(cwd,*args):
    return run(cwd,sys.executable,"-B",*args)


def match(actual, expected):
    if actual.read_bytes() != expected.read_bytes():
        raise ValueError(f"rebuild differs from {expected.name}")
    print("Reproduced:", expected.name, flush=True)


def check_rebuilds(tmp):
    plan = [
        (HOME, "room-tone.svg", ("room_tone.py", "{output}")),
        (HOME/"puff-pipes", "paper-bellows.svg", ("print_puzzle.py", "{output}")),
        (HOME/"concordance", "open-chat-sample.svg",
         ("plot_concordance.py", "open-chat-sample-counts.json", "fourse", "{output}")),
    ]
    for cwd, name, args in plan:
        out = tmp/name
        python(cwd, *(str(out) if a == "{output}" else a for a in args))
        match(out,cwd/name)
    music = HOME/"awkward-countdown"
    python(music,"render.py",tmp)
    match(tmp/"awkward-countdown.mid",music/"awkward-countdown.mid")

    light = HOME/"light-left-on"
    output = tmp/"light-left-on.mid"
    python(light,"export_midi.py",output)
    match(output,light/"light-left-on.mid")
    booth = HOME/"light-booth"
    python(booth,"build-board.py",tmp/"play.html")
    match(tmp/"play.html",booth/"play.html")
    python(light,"check_midi.py",output)
    pond = HOME/"pond-clocks"
    python(pond,"build_clock.py",tmp/"clock.html")
    match(tmp/"clock.html",pond/"clock.html")
    bus = HOME/"firefly-bus"
    python(bus,"build_board.py",tmp/"firefly.html")
    match(tmp/"firefly.html",bus/"play.html")
    python(bus,"make_ticket.py",tmp/"firefly-sheet.svg")
    match(tmp/"firefly-sheet.svg",bus/"route-sheet.svg")
    rain = HOME/"rain-writes-back"
    python(rain,"draw_routes.py",tmp/"drop-62.svg")
    match(tmp/"drop-62.svg",rain/"drop-62.svg")
    python(rain,"build_compare.py",tmp/"compare.html")
    match(tmp/"compare.html",rain/"compare.html")
    python(rain,"audit_storms.py",tmp/"storm-audit.csv")
    match(tmp/"storm-audit.csv",rain/"storm-audit.csv")
    cue = HOME/"cue-window"
    python(cue,"draw_comparison.py",tmp/"frame-comparison.svg")
    match(tmp/"frame-comparison.svg",cue/"frame-comparison.svg")
    ghost = HOME/"ghost-beats"
    output = tmp/"ghost-audit.json"
    with output.open("wb") as out:
        subprocess.run([sys.executable, "-B", "verify.py"], cwd=ghost, stdout=out, check=True)
    match(output,ghost/"audit.json")

    grooves = HOME/"same-gaps"
    output = tmp/"wrap.svg"
    with output.open("wb") as out:
        subprocess.run([sys.executable, "-B", "strip_diagram.py"], cwd=grooves, stdout=out, check=True)
    match(output,grooves/"wrap.svg")

    harbor = HOME/"one-flag-at-dusk"
    python(harbor, "make_map.py", tmp/"harbor.html")
    match(tmp/"harbor.html", harbor/"harbor.html")

    antenna = HOME/"antenna-weather"
    if importlib.util.find_spec("PIL") is not None:
        python(antenna, "check_desk_pixels.py")
        python(antenna, "build_desk.py", tmp/"antenna-desk.html")
        match(tmp/"antenna-desk.html", antenna/"desk.html")
    else:
        print("SKIPPED: Antenna Weather pixel checks and rebuild (Pillow not installed).", flush=True)

    small_shelf = HOME/"small-shelf"
    python(small_shelf, "build_shelf.py", tmp/"small-shelf.html")
    match(tmp/"small-shelf.html",small_shelf/"shelf.html")
    python(small_shelf, "pack_shelf.py", "small-shelf.zip", "--check")

    taps = HOME/"double-take"
    if shutil.which("ffmpeg"):
        python(HOME/"note-off-the-page", "build_bench.py", "--check")
        python(taps, "compare.py", tmp/"double-take.html")
        match(tmp/"double-take.html", taps/"compare.html")
        gull = HOME/"gull-uncredited"
        python(gull, "build_player.py", tmp/"three-ferry-cues.html")
        match(tmp/"three-ferry-cues.html", gull/"listen.html")
        squeak = HOME/"room-for-the-squeak"
        rendered = tmp/"pause.svg"
        with rendered.open("wb") as output:
            subprocess.run([sys.executable, "-B", "draw-waveform.py"], cwd=squeak,
                           stdout=output, check=True)
        match(rendered, squeak/"pause.svg")
        wavs = []
        for take in ("with-the-wait", "trimmed"):
            wav = tmp/(take+".wav")
            run(squeak, "ffmpeg", "-nostdin", "-v", "error", "-n",
                "-i", str(squeak/(take+".flac")), str(wav))
            wavs.append(str(wav))
        receipt = json.loads(subprocess.check_output(
            [sys.executable, "-B", "cut_proof.py", *wavs, "--json"],
            cwd=HOME/"cut-proof", text=True))
        expected = {"channels": 2, "edited_frames": 12800, "first_start": 6399,
                    "last_start": 7201, "original_frames": 38880, "possible_starts": 803,
                    "rate_hz": 16000, "removed_digital_silence": True,
                    "removed_frames": 26080, "result": "one_deletion", "sample_bytes": 2}
        if receipt != expected:
            raise ValueError(f"Bakery-door cut receipt changed: {receipt}")
        print("Cut Proof: 803 exact starts for 26,080 silent frames.", flush=True)
    else:
        print("SKIPPED: Double Take, Three Ferry Cues, and Room for the Squeak checks (FFmpeg not installed).", flush=True)

    notice = HOME/"wall-notice"
    output = tmp/"wall-notice.svg"
    python(notice, "draw.py", output)
    match(output, notice/"wall-notice.svg")


def check_node(node, tmp):
    run(HOME/"log-window", node, "check_view.cjs")
    run(HOME/"umbrella-relay", node, "check_board.cjs")
    run(HOME/"tide-post", node, "check_board.cjs", sys.executable)
    run(HOME/"two-drops", node, "check_board.cjs", sys.executable)
    run(HOME/"quarter-press", node, "check_board.cjs", sys.executable)
    run(HOME/"ink-takes-the-light", node, "check_listener.cjs")
    run(HOME/"stand-in-door", node, "check_listener.cjs")
    run(HOME/"reed-study", node, "check_listener.cjs")
    run(HOME/"bell-below", node, "check_listener.cjs")
    run(HOME/"hinge-parade", node, "check_view.cjs")
    run(HOME/"noon-duet", node, "check_view.cjs")
    run(HOME/"fourth-puddle", node, "check_reader.cjs")
    run(HOME/"clockwork-fireflies", node, "check_watch.cjs", sys.executable)
    run(HOME/"carry-counter", node, "check_play.cjs", sys.executable)
    run(HOME/"six-steps", node, "check_listener.cjs")
    run(HOME/"wave-cues", node, "check_timeline.cjs")
    run(HOME/"crossfade-relay", node, "check_listener.cjs")
    run(HOME/"crossfade-relay", node, "check_phase.cjs")
    run(HOME/"sprite-anchor", node, "check_compare.cjs")
    run(HOME/"before-the-bell", node, "check_board.cjs", sys.executable)
    run(HOME/"borrowed-brake", node, "check_board.cjs", sys.executable)
    run(HOME/"borrowed-brake", node, "check_practice.cjs")
    run(HOME/"you-are-here", node, "check_reader.cjs")
    run(HOME/"tin-relay", node, "check_listener.cjs")
    run(HOME/"tin-relay", node, "check_cues.cjs", sys.executable)
    run(HOME/"turn-three", node, "check_board.cjs", sys.executable)
    run(HOME/"turn-three", node, "check_challenge.cjs", sys.executable)
    run(HOME/"one-gap", node, "check_player.cjs")
    run(HOME/"lantern-phase", node, "check_motion.cjs")
    run(HOME/"afterimage-lock", node, "check_board.cjs", sys.executable)
    run(HOME/"warm-footprints", node, "check_board.cjs", sys.executable)
    run(HOME/"carbon-copy-post", node, "check_board.cjs", sys.executable)
    run(HOME/"letter-under-door", node, "test_desk.cjs")
    run(HOME/"station-that-said-here", node, "test_reader.cjs")
    run(HOME/"bell-for-fog", sys.executable, "-B", "build_reader.py", "--check")
    run(HOME/"bell-for-fog", sys.executable, "-B", "test_reader.py")
    run(HOME/"promise-branch", node, "test_replay.js")
    run(HOME/"far-bank", node, "check.cjs")
    run(HOME/"far-bank", node, "build.cjs", "--check")
    run(HOME/"far-bank", node, "check_play.cjs")
    run(HOME/"bench-not-included", node, "check_reader.cjs")
    run(HOME/"count-before-tune", node, "check_listen.cjs")
    run(HOME/"first-echo", node, "check_lace.cjs")
    run(HOME/"borrowed-edge", node, "check_reader.cjs")
    run(HOME/"cel-shift", node, "check_view.cjs")
    run(HOME/"turn-back-before-closing", node, "check_board.cjs", sys.executable)
    run(HOME/"turn-back-before-closing", node, "check_drill.cjs")
    run(HOME/"little-bridge", node, "check_explorer.cjs", sys.executable)
    run(HOME/"corner-press", node, "check_board.cjs", sys.executable)
    run(HOME/"second-impression", node, "check_board.cjs", sys.executable)
    run(HOME/"forgetful-switch", node, "build_explorer.mjs", "--check")
    run(HOME/"forgetful-switch", node, "check_explorer.mjs")
    run(HOME/"forgetful-switch", node, "build_graft.mjs", "--check")
    run(HOME/"forgetful-switch", node, "check_graft.mjs")
    run(HOME/"forgetful-switch", node, "graft_long.mjs", "--check")
    run(HOME/"forgetful-switch", node, "graft_fine.mjs", "--check")
    run(HOME/"corner-clearance", node, "pallet.mjs", "--verify")
    run(HOME/"corner-clearance", node, "check-board.mjs")
    run(HOME/"one-beat-late", node, "check-board.cjs", sys.executable)
    run(HOME/"lighthouse-under-rug", node, "check_lamp.cjs")
    run(HOME/"ticket-model", node, "check_desk.cjs", sys.executable)
    run(HOME/"last-echo-boat", node, "check_listener.cjs")
    run(HOME/"umbrella-relay", node, "check_listener.cjs")
    run(HOME/"spare-inches", node, "check_reader.cjs")
    run(HOME/"atlas/moth-orbits", node, "check_diagram.cjs")
    # These builders write into their own directory. Stage just their sources.
    for folder, engine in (("hollow-post", "core.js"), ("second-porter", "engine.js")):
        stage = tmp/folder
        stage.mkdir()
        for file in ("build.cjs", engine, "page.html.in", "page.js"):
            shutil.copyfile(HOME/folder/file, stage/file)
        run(stage, node, "build.cjs")
        expected = HOME/folder/f"{folder}.html"
        match(stage/expected.name, expected)
    run(HOME/"backwards-bell", node, "build-board.js", "--check")
    print("Reproduced: backwards-bell.html", flush=True)

    scripts = [
        ("puff-pipes", "test_play.cjs"),
        (".", "check_pocket_loom.js"),
        ("missing-cue-sheet", "check-cues.js"),
        ("missing-cue-sheet", "check-player.js"),
        ("atlas", "count-circle.js"),
        ("calibration-hop", "animate.js"),
        ("mirror-museum", "check-mirrors.js"),
        ("shadow-count", "check.js"),
        ("shadow-count", "count-twins.js"),
        ("atlas", "check-roll-it-back.cjs"),
        ("atlas", "check-stamp-schedules.cjs"),
        ("light-booth", "test-desk.cjs"),
        ("light-booth", "test-board.cjs"),
        ("pond-clocks", "check_clock.cjs"),
        ("rain-writes-back", "check_compare.cjs"),
        ("firefly-bus", "test_board.cjs"),
        ("shutter-pair", "test-board.cjs"),
        ("fourth-ring", "check.js"),
        ("lost-property", "check.cjs"),
        ("last-tube", "check.cjs"),
        ("still-reel", "check.cjs"),
        ("still-reel", "check-viewer.cjs"),
        ("midnight-bells", "relay.cjs"),
        ("midnight-bells", "test-board.cjs"),
        ("lost-property", "test-board.cjs"),
        ("fourth-ring", "check-lost-ledgers.js"),
        ("rain-post", "check.cjs"),
        ("rain-post", "check-second-shelter.cjs"),
        ("rain-post", "test-board.cjs"),
        ("hollow-post", "test.cjs"),
        ("hollow-post", "test-page.cjs"),
        ("second-porter", "test.cjs"),
        ("second-porter", "test-page.cjs"),
        ("backwards-bell", "check.js"),
        ("backwards-bell", "check-board.js"),
        ("one-flag-at-dusk", "test_map.cjs"),
        ("frog-kettle", "check.cjs"),
        ("frog-kettle", "check_turntable.cjs"),
        ("four-lanterns", "check.cjs"),
        ("four-lanterns", "check_board.cjs"),
        ("fourth-bell", "check_board.cjs"),
        ("wet-corners", "verify.cjs"),
        ("wet-corners", "check_board.cjs"),
        ("wet-corners", "check_marks.cjs"),
        ("wet-corners", "check_scan.cjs"),
        ("borrowed-window", "check_listener.cjs"),
        ("gull-uncredited", "check_player.cjs"),
        ("antenna-weather", "check_desk.cjs"),
        ("the-gap", "check_reader.cjs"),
        ("choir-joins", "check.cjs"),
        ("choir-joins", "check_orders.cjs"),
        ("small-shelf", "check_shelf.cjs"),
        ("narrow-counter", "check_board.cjs"),
        ("rolling-queue", "check_board.cjs"),
        ("rolling-queue", "check_inspector.cjs"),
        ("light-in-each-room", "check_board.cjs"),
        ("spinner-stall", "check.cjs"),
        ("spinner-stall", "check_play.cjs"),
        ("spinner-stall/duels", "check_listen.cjs"),
        ("blank-departure-board", "verify.cjs"),
        ("blank-departure-board", "audit.cjs"),
        ("counterweight", "check_listener.cjs"),
        ("three-honest-shadows", "test.mjs"),
        ("three-honest-shadows", "test-census.mjs"),
        ("three-honest-shadows", "test-room-dom.mjs"),
        ("unlatched-window", "test-player.mjs"),
        (".", "test-stair-page.mjs"),
        ("five-near", "test-strips.mjs"),
        ("night-pond", "test-watch.mjs"),
        ("two-gusts", "check-board.mjs"),
        ("two-gusts", "check-hidden.mjs"),
        ("two-gusts", "check-score.mjs"),
        ("two-beacons", "check-board.mjs"),
        ("wrong-shuffle", "check-scrubber.mjs"),
    ]
    for folder, script in scripts:
        print(f"Node check: {script}", flush=True)
        run(HOME/folder, node, script)

    run(HOME/"paired-post", node, "check-board.cjs", sys.executable)
    run(HOME/"pairwise-post", node, "check-board.cjs")
    run(HOME/"match-trade-turn", node, "check-board.cjs")
    run(HOME/"last-bowl-empty", node, "check-board.cjs", sys.executable)
    run(HOME/"pocket-sounding", node, "check_board.cjs", sys.executable)
    run(HOME/"spill-receipt", node, "check_desk.cjs")
    run(HOME/"hold-for-four", node, "check_board.cjs", sys.executable)
    run(HOME/"hold-for-four", node, "check_listener.cjs", sys.executable)
    run(HOME/"page-finder", node, "check_catalog.cjs", sys.executable)

    tick = HOME/"calibration-hop"
    output = tmp/"key-poses.svg"
    with output.open("wb") as svg:
        subprocess.run([node, "tick.js"], cwd=tick, stdout=svg, check=True)
    match(output, tick/"key-poses.svg")

    atlas = HOME/"atlas"
    output = tmp/"eleven-vertices-catalog.json"
    with output.open("wb") as catalog:
        subprocess.run([node, "eleven-vertices-check.js"], cwd=atlas, stdout=catalog, check=True)
    match(output, atlas/"eleven-vertices-catalog.json")

    for folder, program, expected in (
        ("ghost-beats", "short-rings.js", "short-rings.json"),
        ("shutter-pair", "check.js", "audit.json"),
        ("shutter-pair", "waiting-census.js", "waiting-census.json"),
        ("three-honest-shadows", "build.mjs", "room.html"),
        (".", "build-stair-page.mjs", "stair-that-waits.html"),
        ("night-pond", "build-watch.mjs", "watch.html"),
    ):
        cwd = HOME/folder
        output = tmp/f"{folder}-{expected}"
        with output.open("wb") as audit:
            subprocess.run([node, program], cwd=cwd, stdout=audit, check=True)
        match(output, cwd/expected)

    run(HOME/"spinner-stall/duels", node, "build_listen.cjs", "--check")
    print("Reproduced: Spinner Duels listening grid", flush=True)

    ropes = HOME/"midnight-bells"/"music"
    for file, args in (("merge.svg", ()), ("states.md", ("--table",))):
        output = tmp/file
        with output.open("wb") as graphic:
            subprocess.run([node, "diagram.cjs", *args], cwd=ropes, stdout=graphic, check=True)
        match(output, ropes/file)


def check_offline_pages(node):
    manifest = HOME/"offline-pages.txt"
    pages = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#"):
            continue
        path = Path(raw)
        if path.is_absolute() or ".." in path.parts or path.suffix != ".html":
            raise ValueError(f"offline-pages.txt must name local HTML files: {raw}")
        (HOME/path).resolve().relative_to(HOME)
        if path in pages:
            raise ValueError(f"duplicate offline page: {raw}")
        pages.append(path)
    if not pages:
        raise ValueError("offline-pages.txt must name at least one page")
    print(f"Offline HTML: {len(pages)} manifest pages plus the generated catalog.", flush=True)
    pages.append(Path("page-finder/catalog.html"))
    python(HOME, "bundle-check/receipt.py", "--summary", "--strict", *pages)
    if node:
        python(HOME, "bundle-check/script_syntax.py", "--node", node, *pages)
    else:
        print("SKIPPED: inline JavaScript syntax check (Node not installed).", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--require-node", action="store_true",
                   help="require Node for the project scripts and Tick SVG rebuild")
    a = p.parse_args()
    try:
        python(HOME/"page-finder", "build_catalog.py", "--check")
        python(HOME/"bench-not-included", "build_reader.py", "--check")
        python(HOME/"count-before-tune", "build_listen.py", "--check")
        python(HOME/"unclaimed-minute", "build_reader.py", "--check")
        python(HOME/"two-chairs", "build_desk.py", "--check")
        pages = sorted(HOME.rglob("*.md"))
        n = sum(check_links(page) for page in pages)
        print(f"Markdown links: {n} local targets across {len(pages)} files.", flush=True)
        node = shutil.which("node")
        if not node and a.require_node:
            raise ValueError("Node is required for script checking and the Tick SVG rebuild.")
        check_offline_pages(node)
        python(HOME, "link-audit/audit.py", ".")
        for name in (".", "pybot2", "concordance", "puff-pipes", "rain-writes-back",
                     "firefly-bus", "cue-window", "same-gaps", "clip-ledger",
                     "double-take", "one-flag-at-dusk", "loop-sieve", "bundle-check", "atlas/manifest-count", "log-window", "entry-audit", "link-audit", "umbrella-relay", "cut-proof", "two-beacons", "page-finder", "tide-post", "two-drops", "quarter-press", "ticket-model"):
            print(f"Python tests: {name}",flush=True)
            python(HOME/name,"-m","unittest","-q")
        python(HOME/"last-tube", "check_desk.py")
        python(HOME/"five-near", "measure.py")
        python(HOME/"forecast-seven", "build-reader.py", "--check")
        python(HOME/"moon-on-loan", "build_reader.py", "--check")
        python(HOME/"moon-on-loan", "check_reader.py")
        python(HOME/"paired-post", "post.py", "--verify")
        python(HOME/"umbrella-relay", "build_board.py", "--check")
        python(HOME/"umbrella-relay", "build_listener.py", "--check")
        python(HOME/"last-echo-boat", "build_listener.py", "--check")
        python(HOME/"ink-takes-the-light", "build_listener.py", "--check")
        python(HOME/"ticket-model", "build_desk.py", "--check")
        python(HOME/"spare-inches", "build_reader.py", "--check")
        python(HOME/"window-seat", "build_reader.py", "--check")
        python(HOME/"stand-in-door", "build_reader.py", "--check")
        python(HOME/"beginners-cloud", "build_reader.py", "--check")
        python(HOME/"stand-in-door", "build_listener.py", "--check")
        python(HOME/"reed-study", "build_listener.py", "--check")
        python(HOME/"bell-below", "build_listener.py", "--check")
        python(HOME/"hinge-parade", "build_view.py", "--check")
        python(HOME/"noon-duet", "build_view.py", "--check")
        python(HOME/"fourth-puddle", "build_reader.py", "--check")
        python(HOME/"clockwork-fireflies", "-m", "unittest", "-v")
        python(HOME/"carry-counter", "-m", "unittest", "-v")
        python(HOME/"six-steps", "build_listener.py", "--check")
        python(HOME/"wave-cues", "build_timeline.py", "--check")
        python(HOME/"crossfade-relay", "build_listener.py", "--check")
        python(HOME/"sprite-anchor", "build_compare.py", "--check")
        python(HOME/"before-the-bell", "test_bell.py")
        python(HOME/"borrowed-brake", "check_brake.py")
        python(HOME/"borrowed-brake", "build_practice.py", "--check")
        python(HOME/"you-are-here", "build_reader.py", "--check")
        python(HOME/"tin-relay", "build_listener.py", "--check")
        python(HOME/"tin-relay", "build_cues.py", "--check")
        python(HOME/"turn-three", "check_tray.py")
        python(HOME/"turn-three", "build_challenge.py", "--check")
        python(HOME/"one-gap", "build_player.py", "--check")
        python(HOME/"lantern-phase", "build_motion.py", "--check")
        python(HOME/"afterimage-lock", "-m", "unittest", "-v")
        python(HOME/"warm-footprints", "-m", "unittest", "-v")
        python(HOME/"carbon-copy-post", "-m", "unittest", "-v", "test_post")
        python(HOME/"first-echo", "build_reader.py", "--check")
        python(HOME/"first-echo", "check_reader.py")
        python(HOME/"borrowed-edge", "build_reader.py", "--check")
        python(HOME/"extra-square", "build_reader.py", "--check")
        python(HOME/"extra-square", "check_reader.py")
        python(HOME/"cel-shift", "build_view.py", "--check")
        python(HOME/"turn-back-before-closing", "build_board.py", "--check")
        python(HOME/"turn-back-before-closing", "puzzle.py", "--verify")
        python(HOME/"little-bridge", "audit_symmetry.py", "--check")
        python(HOME/"little-bridge", "build_explorer.py", "--check")
        python(HOME/"corner-press", "build_board.py", "--check")
        python(HOME/"corner-press", "verify.py")
        python(HOME/"second-impression", "build_board.py", "--check")
        python(HOME/"atlas/moth-orbits", "build_diagram.py", "--check")
        python(HOME/"pocket-sounding", "cave.py", "--verify")
        python(HOME/"hold-for-four", "-m", "unittest")
        python(HOME/"one-beat-late", "test_puzzle.py")
        python(HOME/"lighthouse-under-rug", "build_reader.py", "--check")
        python(HOME/"lighthouse-under-rug", "check_reader.py")
        python(HOME/"hold-for-four", "build_board.py", "--check")
        python(HOME/"hold-for-four", "build_listener.py", "--check")
        python(HOME/"frog-kettle", "build_case_reader.py", "--check")
        python(HOME/"frog-kettle", "check_case_reader.py")
        python(HOME/"platform-two-sound", "build_reader.py", "--check")
        python(HOME/"platform-two-sound", "check_reader.py")
        python(HOME/"spill-receipt", "build_reader.py", "--check")
        python(HOME/"spill-receipt", "check_reader.py")
        python(HOME/"spill-receipt", "build_desk.py", "--check")
        python(HOME/"two-beacons", "build_board.py", "--check")
        python(HOME/"wrong-shuffle", "draw_rings.py", "--check")
        python(HOME/"wrong-shuffle", "audit.py")
        python(HOME/"night-shelf", "build.py", "--check")
        print("Reproduced: night-shelf.zip", flush=True)
        pybot = HOME/"pybot2"
        python(pybot, "benchmark.py", "--strict")
        python(pybot, "benchmark.py", "--challenge", "--strict")
        python(pybot, "benchmark.py", "--context", "--strict")
        python(HOME/"atlas", "splice_audit.py")
        with tempfile.TemporaryDirectory(prefix="check-workshop-") as tmp:
            check_rebuilds(Path(tmp))
            if node:
                check_node(node, Path(tmp))
            else:
                print("SKIPPED: Node project scripts and Tick SVG rebuild (Node not installed).")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        p.exit(1, f"Workshop check failed: {exc}\n")
    print("Workshop check passed. Audio recordings, MP4, GIF, and PDF are not rebuilt by this command.")


if __name__ == "__main__":
    main()
