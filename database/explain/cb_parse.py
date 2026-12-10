import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as handle:
    data = json.load(handle)
print("status", data.get("status"))
print("errors", json.dumps(data.get("errors"), ensure_ascii=False)[:2000])
print("metrics", data.get("metrics"))
