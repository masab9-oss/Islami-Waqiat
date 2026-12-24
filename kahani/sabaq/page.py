"""Settings of the sabaq Facebook page (never a video post). page.py check | set"""
import os, sys, time
sys.path.insert(0, os.getcwd())
import requests, dup_guard
G, PAGE = dup_guard.G, "1598469720011874"
D = os.path.dirname(os.path.abspath(__file__)) + "/page/"
ABOUT = "Ek sawal, ek purana waqia, aaj ki zindagi, aur ek chhota sa sabaq. Hamari apni cartoon kahaniyan."
DESC = ("Har video ek sawal se shuru hoti hai, phir ek sacha waqia, phir hamari aaj ki zindagi, aur aakhir mein ek chhota sa kaam jo aaj hi ho sake.\n\n"
        "Script aur cartoon tasveerein hamari apni hain. Jahan hadith aati hai, us ka hawala video par likha hota hai.")
acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token&limit=100")
acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = next(a["access_token"] for a in acc if a["id"] == PAGE)
def show(when):
    r = requests.get(G + PAGE, params={"access_token": tok, "fields": "name,about,description,category,website,is_published,followers_count,cover,picture.type(large){url,is_silhouette}"}, timeout=60).json()
    print("RESULT", when, {k: (v if k not in ("cover", "picture") else (v.get("id") or v.get("data", {}).get("is_silhouette"))) for k, v in r.items()}, flush=True)
def post(path, what, files=None, **d):
    r = requests.post(G + path, data={"access_token": tok, **d}, files=files, timeout=120).json()
    print("RESULT", what, "OK" if r.get("success") or r.get("id") else r.get("error", r), flush=True)
    return r
show("before")
if sys.argv[1] == "bio":
    u = requests.get(G + PAGE + "/picture", params={"access_token": tok, "width": 720, "redirect": "0"}, timeout=60).json()["data"]
    open(D + "old_picture.jpg", "wb").write(requests.get(u["url"], timeout=60).content)   # what the page had before we change it
    post(PAGE, "about", about=ABOUT)
    post(PAGE, "description", description=DESC)
    time.sleep(5); show("after")
if sys.argv[1] == "art":
    post(PAGE + "/picture", "profile picture", files={"source": open(D + "profile.jpg", "rb")}, no_feed_story="true")
    r = post(PAGE + "/photos", "cover upload", files={"source": open(D + "cover.jpg", "rb")}, published="false")
    if r.get("id"): post(PAGE, "cover", cover=r["id"], no_feed_story="true")
    time.sleep(10); show("after")
if sys.argv[1] == "pic":
    post(PAGE + "/picture", "profile picture", files={"source": open(D + "profile.jpg", "rb")}, no_feed_story="true")
    time.sleep(12)
    u = requests.get(G + PAGE + "/picture", params={"access_token": tok, "width": 480, "redirect": "0"}, timeout=60).json()["data"]
    open(D + "live_picture.jpg", "wb").write(requests.get(u["url"], timeout=60).content)   # read back what the page shows now
