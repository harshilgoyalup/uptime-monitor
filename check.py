"""Uptime + SSL expiry checker. Standard library only — no pip install needed."""
import json
import socket
import ssl
import sys
import time
import urllib.request
from datetime import datetime, timezone
from urllib.parse import urlparse

TIMEOUT = 15          # seconds per request
SLOW_MS = 5000        # warn if slower than this
SSL_WARN_DAYS = 14    # warn if certificate expires within this many days


def check_http(url):
    start = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "uptime-monitor/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:
        return None, None, f"unreachable ({e.__class__.__name__}: {e})"
    ms = int((time.time() - start) * 1000)
    if code >= 400:
        return code, ms, f"HTTP {code}"
    if ms > SLOW_MS:
        return code, ms, f"slow response ({ms} ms)"
    return code, ms, None


def ssl_days_left(url):
    p = urlparse(url)
    if p.scheme != "https":
        return None
    host = p.hostname
    ctx = ssl.create_default_context()
    with socket.create_connection((host, p.port or 443), timeout=TIMEOUT) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as s:
            cert = s.getpeercert()
    expires = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
    return (expires - datetime.now(timezone.utc)).days


def main(path="sites.txt"):
    with open(path) as f:
        urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    problems, rows = [], []
    for url in urls:
        code, ms, err = check_http(url)
        days = None
        if err is None or not err.startswith("unreachable"):
            try:
                days = ssl_days_left(url)
                if days is not None and days < SSL_WARN_DAYS:
                    err = (err + "; " if err else "") + f"SSL expires in {days} days"
            except Exception as e:
                err = (err + "; " if err else "") + f"SSL error ({e})"
        status = "❌" if err else "✅"
        rows.append(f"| {status} | {url} | {code or '-'} | {ms or '-'} | {days if days is not None else '-'} | {err or 'OK'} |")
        if err:
            problems.append(f"- **{url}** — {err}")
        print(f"{status} {url}  code={code} ms={ms} ssl_days={days} {err or ''}")

    report = "| | Site | HTTP | ms | SSL days left | Note |\n|---|---|---|---|---|---|\n" + "\n".join(rows)
    with open("report.md", "w") as f:
        f.write(report + "\n")
    with open("problems.md", "w") as f:
        f.write("\n".join(problems))

    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
