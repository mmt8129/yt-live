import json
import os
import re
import subprocess
import time

CHANNELS = [
    ("Kemal Sunal Filmleri", "https://www.youtube.com/watch?v=CrB2M8gKWo0"),
    ("Tom ve Jerry", "https://www.youtube.com/watch?v=400k2SKoeh4"),
    ("Güldür Güldür", "https://www.youtube.com/watch?v=-Gr6jzWUUlg"),
    ("Bizimkiler", "https://www.youtube.com/watch?v=jvC6-s5exnI"),
    ("Yedi Numara", "https://www.youtube.com/watch?v=rS5dHYQsSxs"),
    ("Karlı Havada Yürüyüş", "https://www.youtube.com/watch?v=VX-NePojupM"),
    ("Yeşilçam", "https://www.youtube.com/watch?v=GQ6t0cq2n2c"),
    ("Yeşilçam 2", "https://www.youtube.com/watch?v=ipG8LTPdR0Y"),
    ("Yeşilçam 3", "https://www.youtube.com/watch?v=i2hNctAT7jE"),
    ("Kemal Sunal 1", "https://www.youtube.com/watch?v=AEwNCbcVDEY"),
    ("Ersoy Film", "https://www.youtube.com/watch?v=czyGeJT32pw"),
    ("Belgesel", "https://www.youtube.com/watch?v=gC_YZh_OHRc"),
    ("Aşkı Memnu", "https://www.youtube.com/watch?v=JpP13Wp1ke0"),
    ("Yaprak Dökümü", "https://www.youtube.com/watch?v=crwxJBQKWj4"),
]

results = {}

previous = {}
try:
    with open("test.json", encoding="utf-8") as f:
        previous = json.load(f).get("channels", {})
except Exception:
    previous = {}

for name, url in CHANNELS:
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--skip-download",
        "-f", "best[protocol^=m3u8]/best",
        "-g",
    ]
    if os.path.exists("cookies.txt"):
        cmd += ["--cookies", "cookies.txt"]
    cmd.append(url)

    print(name, "calisiyor:", " ".join(cmd))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    print(proc.stdout)
    print(proc.stderr)

    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip().startswith("http")]
    pick = ""
    for line in lines:
        if ".m3u8" in line:
            pick = line
            break
    if not pick and lines:
        pick = lines[0]

            if not pick:
        old_url = previous.get(name, "")
        match = re.search(r"expire/(\d+)", old_url)
        if match and int(match.group(1)) > int(time.time()) + 600:
            pick = old_url
            print(name, "eski link korundu")

    results[name] = pick
    print(name, "secilen:", pick)
    time.sleep(3)

with open("test.json", "w", encoding="utf-8") as f:
    json.dump({"time": int(time.time()), "channels": results}, f, ensure_ascii=False, indent=2)

with open("test.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
    for name, url in results.items():
        if url:
            f.write(f"#EXTINF:-1,{name}\n{url}\n")

print("bitti", results)
