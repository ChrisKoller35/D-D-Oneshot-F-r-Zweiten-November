import os, sys, json, base64, urllib.request
model, out = sys.argv[1], sys.argv[2]
prompt = ("A single sheet of very old, burnt parchment, photographed flat from directly above on a dark wooden table, portrait orientation, "
 "filling almost the whole frame. The parchment is yellow-brown, stained, creased, with scorched blackened edges and two or three "
 "burn holes with charred brown rims, the bottom edge torn off raggedly. Completely BLANK: no writing, no text, no letters, no symbols, "
 "no drawings, no seal. Realistic, soft candlelight, slight vignette, high detail.")
body = {"contents":[{"parts":[{"text": prompt}]}],
        "generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"3:4","imageSize":"2K"}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    data=json.dumps(body).encode(), headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GOOGLE_API_KEY"]})
r = json.load(urllib.request.urlopen(req, timeout=300))
for p in r["candidates"][0]["content"]["parts"]:
    if "inlineData" in p:
        open(out,"wb").write(base64.b64decode(p["inlineData"]["data"])); print("ok", out); break
else: print(json.dumps(r)[:500])
