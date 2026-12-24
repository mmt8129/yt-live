import json, time
from urllib.parse import unquote
from playwright.sync_api import sync_playwright

CHANNELS = [
    ("NOW", "https://www.nowtv.com.tr/canli-yayin", "nowtv"),
    ("CNN Turk", "https://www.cnnturk.com/canli-yayin", "cnnturk"),
    ("【entity-ATV¦canonical_name=ATV】", "https://www.atv.com.tr/canli-yayin", "【entity-atv¦canonical_name=ATV】"),
    ("【entity-NTV¦canonical_name=NTV】", "https://www.ntv.com.tr/canli-yayin/ntv", "【entity-ntv¦canonical_name=NTV】"),
    ("【entity-Kanal D¦canonical_name=Kanal D】", "https://www.kanald.com.tr/canli-yayin", "kanald"),
]

results = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--autoplay-policy=no-user-gesture-required"])
    for name, page_url, hint in CHANNELS:
        found = []
        page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")
        page.on("response", lambda r: found.append(r.url) if ".m3u8" in r.url.lower() else None)
        try:
            page.goto(page_url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(20000)
        except Exception as e:
            print(name, "HATA", e)
        print(name, "bulunanlar:", found)
        cleaned = []
        for u in found:
                        if "securevideotoken" in u and "url=" in u.lower():
                u = unquote(u.lower().split("url=", 1)[1].split("&")[0])
            if u not in cleaned:
                cleaned.append(u)
        print(name, "temizlenenler:", cleaned)
        pick = ""
        for u in cleaned:
            if hint in u.lower() and "playlist" in u.lower():
                pick = u
                break
        if not pick:
            for u in cleaned:
                if hint in u.lower():
                    pick = u
                    break
        if not pick and cleaned:
            pick = cleaned[0]
        results[name] = pick
        print(name, "secilen:", pick)
        page.close()
    browser.close()

with open("test.json", "w", encoding="utf-8") as f:
    json.dump({"time": int(time.time()), "channels": results}, f, ensure_ascii=False, indent=2)

with open("test.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
    for name, url in results.items():
        if url:
            f.write(f"#EXTINF:-1,{name} GH\n{url}\n")
print("bitti", results)
