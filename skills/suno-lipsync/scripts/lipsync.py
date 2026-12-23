import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

AUDIO = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".opus", ".aiff"}


def inventory(source):
    for path in sorted(source.rglob("*")) if source.is_dir() else [source]:
        if not path.is_file() or "__MACOSX" in path.parts or path.name.startswith("._"):
            continue
        if path.suffix.lower() in AUDIO:
            yield path, None
        elif path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                for item in archive.infolist():
                    name = Path(item.filename)
                    if (name.suffix.lower() in AUDIO and not item.is_dir()
                            and "__MACOSX" not in name.parts and not name.name.startswith("._")):
                        yield path, item


def analyze(path, item, target, ffmpeg, rhubarb):
    with tempfile.TemporaryDirectory() as tmp:
        audio = path
        if item:
            audio = Path(tmp) / ("source" + Path(item.filename).suffix)
            with zipfile.ZipFile(path) as archive, archive.open(item) as src, audio.open("wb") as dst:
                shutil.copyfileobj(src, dst)
        wav = Path(tmp) / "input.wav"
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-protocol_whitelist", "file",
                        "-i", audio, "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                        "-c:a", "pcm_s16le", wav], check=True)
        raw = subprocess.check_output([rhubarb, "-r", "phonetic", "-f", "json", wav])
        data = json.loads(raw)
    data["metadata"]["soundFile"] = path.name + ("!/" + item.filename if item else "")
    duration = data["metadata"]["duration"]
    cues = data["mouthCues"]
    end = 0
    for cue in cues:
        if not (end <= cue["start"] <= cue["end"] <= duration + 0.01
                and cue["value"] in set("ABCDEFGHX")):
            raise ValueError(cue)
        end = cue["end"]
    with target.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
    print(target, duration, "s", len(cues), "cues",
          "REST ONLY" if all(c["value"] == "X" for c in cues) else "")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--tracks", type=int, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    root = source if source.is_dir() else source.parent
    tracks = dict(enumerate(inventory(source), 1))
    if not tracks:
        parser.error("No audio files found")
    for number, (path, item) in tracks.items():
        print(number, path.relative_to(root), repr(item.filename) if item else "")
    if not args.tracks:
        return
    if not set(args.tracks) <= tracks.keys():
        parser.error("Unknown track number")
    rhubarb = os.getenv("RHUBARB") or shutil.which("rhubarb")
    if not rhubarb:
        parser.error("Set RHUBARB to the rhubarb executable")
    packages = Path(os.getenv("LOCALAPPDATA", "")) / "Microsoft/WinGet/Packages"
    ffmpeg = os.getenv("FFMPEG") or shutil.which("ffmpeg") or next(
        packages.glob("Gyan.FFmpeg_*/ffmpeg-*/bin/ffmpeg.exe"), None)
    if not ffmpeg:
        parser.error("Set FFMPEG to the ffmpeg executable")
    folder = args.output or root / "lipsync"
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for number in dict.fromkeys(args.tracks):
        path, item = tracks[number]
        stem = Path(item.filename).stem if item else path.stem
        safe = re.sub(r'[^\w .()-]', '_', stem)[:100]
        target = folder / f"{number:02}-{safe}.json"
        if target.exists():
            parser.error(f"{target} exists, choose another --output")
        jobs.append((path, item, target))
    for job in jobs:
        analyze(*job, ffmpeg, rhubarb)


if __name__ == "__main__":
    main()


