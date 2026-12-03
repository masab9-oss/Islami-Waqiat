"""Facebook caption for a short: python fb_caption.py <meta.json> <out.txt>"""
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
cap = m["title"] + "\n\n"
if m.get("source"):
    cap += "Hawala: " + m["source"] + "\n\n"
cap += "Like, share aur page follow karein taake aur waqiat aap tak pahunchein.\n\n#Islam #IslamicStories #IslamiWaqiat #Quran #Urdu #Reels"
open(sys.argv[2], "w", encoding="utf-8").write(cap)
