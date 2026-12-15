"""Facebook caption for a short: python fb_caption.py <meta.json> <out.txt>"""
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
cap = m["title"].replace(" #Shorts", "") + "\n\n"
if m.get("source"):
    cap += "Hawala: " + m["source"] + "\n\n"
cap += "Poori qist aur saari series YouTube par: https://www.youtube.com/@islamiwaqiat-w3l\n\n"
cap += "Like, share aur page follow karein taake aur waqiat aap tak pahunchein.\n\n#Islam #IslamicStories #IslamicWaqiat #Seerah #Quran #Urdu #Reels"
open(sys.argv[2], "w", encoding="utf-8").write(cap)
