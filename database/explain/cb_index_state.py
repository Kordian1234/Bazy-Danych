import base64
import json
import urllib.request

request = urllib.request.Request(
    "http://localhost:8093/query/service",
    data=b"statement=SELECT name, keyspace_id, state FROM system:indexes",
)
request.add_header("Authorization", "Basic " + base64.b64encode(b"Administrator:password").decode())
payload = json.load(urllib.request.urlopen(request, timeout=30))
for row in payload.get("results", []):
    if row.get("state") != "online":
        print(row["keyspace_id"], row["name"], row["state"])
print("not_online_done")
