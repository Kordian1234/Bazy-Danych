import base64
import json
import urllib.parse
import urllib.request

statement = "SELECT elapsedTime, state, phaseTimes FROM system:active_requests"
request = urllib.request.Request(
    "http://localhost:8093/query/service",
    data=urllib.parse.urlencode({"statement": statement}).encode(),
)
request.add_header("Authorization", "Basic " + base64.b64encode(b"Administrator:password").decode())
print(urllib.request.urlopen(request, timeout=30).read().decode())
