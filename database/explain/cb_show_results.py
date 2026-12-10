import json

for name in ("R3", "R4"):
    data = json.load(open(f"/tmp/{name}.exec.json", encoding="utf-8"))
    print(name, json.dumps(data.get("results"), ensure_ascii=False)[:500])
