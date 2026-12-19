import json, os
base = "/Users/apple/Desktop/model cafe/tests/probes/logs/m3/data/data/runs"
run = sorted(os.listdir(base))[0]
attempts = sorted(os.listdir(os.path.join(base, run, "attempts")))
shown = 0
for a in attempts:
    fp = os.path.join(base, run, "attempts", a, "frames.jsonl")
    with open(fp, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            frame = rec.get("frame") or rec.get("msg") or rec
            if not isinstance(frame, dict):
                continue
            method = frame.get("method")
            if method in ("session/request_permission", "session/set_mode"):
                print("== attempt", a, "dir", rec.get("dir"), "method", method)
                print(json.dumps(frame, ensure_ascii=False, indent=1)[:1200])
                shown += 1
            if frame.get("id") is not None and "result" in frame and shown and shown < 3:
                pass
    if shown >= 3:
        break
print("shown", shown)
