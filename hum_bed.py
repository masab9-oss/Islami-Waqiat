"""Real human humming under the Islami Waqiat voice (no instruments, no AI voice).

Recording: "Deep humming noise" by retropttam, CC BY 3.0 (via Wikimedia Commons / Freesound 177276).
Credit is written in every video description. Downloaded once per run; looped smoothly, with a
deeper copy of the same voice under it and a soft echo, kept quiet behind the narration.
"""
import os
import subprocess
import urllib.request

URL = "https://upload.wikimedia.org/wikipedia/commons/0/0c/Deep_humming_noise.wav"
CREDIT = 'Background humming: "Deep humming noise" by retropttam (CC BY 3.0)'
HERE = os.path.dirname(os.path.abspath(__file__))


def _get(path):
    if not os.path.exists(path) or os.path.getsize(path) < 100000:
        req = urllib.request.Request(URL, headers={"User-Agent": "IslamiWaqiatVideoMaker/1.0"})
        open(path, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return path


def hum_bed(total, out):
    src = _get(os.path.join(HERE, "out", "hum_src.wav"))
    T = f"{total + 1:.2f}"
    # trim silence, make a smooth loop (crossfade end into start), repeat to length
    loop = os.path.join(HERE, "out", "hum_loop.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
                    "silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
                    "afade=t=in:d=1.2,afade=t=out:st=6.6:d=1.4,atrim=0:8,aformat=channel_layouts=mono",
                    "-ar", "44100", loop], check=True)
    filt = (
        "[0:a]aloop=loop=-1:size=2000000000,atrim=0:" + T + ",asetpts=N/SR/TB[a];"
        "[1:a]aloop=loop=-1:size=2000000000,atrim=0:" + T + ",asetpts=N/SR/TB,adelay=3500,"
        "asetrate=44100*0.75,aresample=44100,volume=0.6[b];"
        "[2:a]aloop=loop=-1:size=2000000000,atrim=0:" + T + ",asetpts=N/SR/TB,adelay=6500,volume=0.8[c];"
        "[a][b][c]amix=inputs=3:normalize=0,aecho=0.8:0.6:70|160|300:0.3|0.2|0.12,"
        "lowpass=f=3000,afade=t=in:d=2,afade=t=out:st=" + f"{max(0.0, total - 2):.2f}" + ":d=2,"
        "volume=0.5,aformat=channel_layouts=stereo[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", loop, "-i", loop, "-i", loop,
                    "-filter_complex", filt, "-map", "[o]", "-t", T, "-ar", "44100", out], check=True)
