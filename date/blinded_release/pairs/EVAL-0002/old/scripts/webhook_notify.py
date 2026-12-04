import json
import urllib.parse
import urllib.request

ALLOWED_HOSTS = {'hooks.slack.com', 'api.github.com'}

def post_status(url: str, summary: dict) -> int:
    host = urllib.parse.urlparse(url).hostname or ''
    if host not in ALLOWED_HOSTS:
        raise ValueError(f'Blocked unapproved webhook host: {host}')
    req = urllib.request.Request(url, data=json.dumps(summary).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status
