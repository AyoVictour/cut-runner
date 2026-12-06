"""Small fingerprint of a video, so two renders can be compared without moving the video.
  python fingerprint.py <video> > fp.json
Per frame: md5 of every encoded packet (video and sound) and of every decoded picture; plus length, frames, loudness.
"""
import json
import re
import subprocess
import sys


def lines(*a):
    return subprocess.run(list(a), capture_output=True, text=True).stdout.splitlines()


def hashes(f, sel, copy):
    args = ["ffmpeg", "-v", "error", "-i", f, "-map", sel] + (["-c", "copy"] if copy else []) + ["-f", "framemd5", "-"]
    return [ln.split(",")[-1].strip() for ln in lines(*args) if ln and not ln.startswith("#")]


def main():
    f = sys.argv[1]
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", f],
                                  capture_output=True, text=True).stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    out = {"dur": float(d["format"]["duration"]), "size": f'{v["width"]}x{v["height"]}', "fps": v["r_frame_rate"],
           "bytes": int(d["format"]["size"]),
           "lufs": float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]),
           "true_peak": float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]),
           "v_packets": hashes(f, "0:v", True), "a_packets": hashes(f, "0:a", True), "v_frames": hashes(f, "0:v", False)}
    json.dump(out, sys.stdout)


if __name__ == "__main__":
    main()
