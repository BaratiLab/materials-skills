#!/usr/bin/env python3
"""Join the cartoon and the launch tour into one video with a one-second crossfade, and write the posters and the README preview GIF.

    python tools/join_videos.py --cartoon cartoon.mp4 --launch launch.mp4 --prefix PREFIX     # writes docs/media/PREFIX_{cartoon,launch,full}.mp4, posters, preview GIF
"""
import argparse, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from _video_compat import FFMPEG

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def duration(path):
    r = subprocess.run([FFMPEG, "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def run(*a):
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", *a], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cartoon", required=True); ap.add_argument("--launch", required=True); ap.add_argument("--prefix", required=True)
    ap.add_argument("--media", default=os.path.join(ROOT, "docs", "media"))
    a = ap.parse_args()
    os.makedirs(a.media, exist_ok=True)
    c_out = os.path.join(a.media, f"{a.prefix}_cartoon.mp4"); l_out = os.path.join(a.media, f"{a.prefix}_launch.mp4"); f_out = os.path.join(a.media, f"{a.prefix}_full.mp4")
    shutil.copy(a.cartoon, c_out); shutil.copy(a.launch, l_out)
    d0 = duration(c_out)
    run("-i", c_out, "-i", l_out, "-filter_complex",
        f"[0:v][1:v]xfade=transition=fade:duration=1:offset={d0 - 1:.3f},format=yuv420p[v];[0:a][1:a]acrossfade=d=1[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", f_out)
    total = duration(f_out)
    for src, name, t in ((c_out, "cartoon", 20), (l_out, "launch", 12), (f_out, "full", 20)):
        run("-ss", str(t), "-i", src, "-frames:v", "1", "-q:v", "4", os.path.join(a.media, f"poster_{name}.jpg"))
    run("-i", f_out, "-vf", "setpts=PTS/4,fps=10,scale=640:-1:flags=lanczos,split[x][y];[x]palettegen=max_colors=96[p];[y][p]paletteuse=dither=bayer:bayer_scale=4",
        os.path.join(a.media, "preview_full.gif"))
    print(f"full {total:.1f}s (cartoon {d0:.1f}s)")


if __name__ == "__main__":
    main()
