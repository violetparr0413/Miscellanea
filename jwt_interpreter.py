import json
import base64
from pathlib import Path
from datetime import datetime

path = Path.home() / ".codex" / "auth.json"

auth = json.loads(path.read_text(encoding="utf-8"))
token = auth["tokens"]["access_token"]

payload = token.split(".")[1]
payload += "=" * (-len(payload) % 4)

data = json.loads(base64.urlsafe_b64decode(payload))

print("Issued At:", datetime.fromtimestamp(data["iat"]))
print("Expires At:", datetime.fromtimestamp(data["exp"]))
print("Remaining:", datetime.fromtimestamp(data["exp"]) - datetime.now())