"""Check that Nginx forwards to all three backends."""

from collections import Counter
from http.client import HTTPConnection

backends = Counter()
connection = HTTPConnection("localhost", 8080, timeout=10)
try:
    for _ in range(12):
        connection.request("GET", "/status")
        response = connection.getresponse()
        assert response.status == 200, response.status
        upstream = response.getheader("X-Upstream")
        response.read()  # drain response so the connection can be reused
        assert upstream, "Nginx did not expose X-Upstream"
        backends[upstream] += 1
finally:
    connection.close()

for upstream, count in sorted(backends.items()):
    print(f"{upstream}: {count} requests")
assert len(backends) == 3, f"Expected 3 backends, got {len(backends)}"
