import json
import base64
import os
from pathlib import Path
from datetime import datetime, timezone

AUTH_PATH = Path(
    os.environ.get("CODEX_HOME") or Path.home() / ".codex"
) / "auth.json"


def decode_jwt(token):
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload))
    except (AttributeError, IndexError, ValueError, TypeError):
        return {}


def format_date(value):
    if value is None:
        return "N/A"

    try:
        if isinstance(value, (int, float)):
            dt = datetime.fromtimestamp(value, timezone.utc)
        else:
            dt = datetime.fromisoformat(
                value.replace("Z", "+00:00")
            )

        return dt.astimezone().strftime("%Y-%m-%d %H:%M:%S")

    except (ValueError, TypeError, OverflowError, OSError):
        return "N/A"


def display(label, value):
    print(f"{label:<20}: {value if value is not None else 'N/A'}")


def main():
    if not AUTH_PATH.exists():
        print(f"File not found: {AUTH_PATH}")
        return

    auth = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
    tokens = auth.get("tokens") or {}

    mode = auth.get("auth_mode") or (
        "chatgpt" if tokens else
        "api_key" if auth.get("OPENAI_API_KEY") else
        "unknown"
    )

    print("=" * 60)
    print("CODEX AUTH INFORMATION")
    print("=" * 60)

    display("Auth Mode", mode)

    if mode.lower() in ("apikey", "api_key"):
        display("API Key", "Configured" if auth.get(
            "OPENAI_API_KEY") else "N/A")
        display("Expiration Date", "Unknown")
        return

    id_data = decode_jwt(tokens.get("id_token"))
    access_data = decode_jwt(tokens.get("access_token"))

    auth_info = {
        **(access_data.get("https://api.openai.com/auth") or {}),
        **(id_data.get("https://api.openai.com/auth") or {})
    }

    profile = {
        **(access_data.get("https://api.openai.com/profile") or {}),
        **(id_data.get("https://api.openai.com/profile") or {})
    }

    email = (
        id_data.get("email")
        or access_data.get("email")
        or profile.get("email")
    )

    name = id_data.get("name") or profile.get("name")

    account_id = (
        tokens.get("account_id")
        or auth_info.get("chatgpt_account_id")
    )

    plan = auth_info.get("chatgpt_plan_type")

    auth_time = (
        id_data.get("auth_time")
        or access_data.get("auth_time")
    )

    issued_at = access_data.get("iat")
    expires_at = access_data.get("exp")

    print("\n[Account Information]")
    display("Email", email)
    display("Name", name)
    display("Account ID", account_id)
    display("Plan Type", plan.upper() if plan else None)

    print("\n[Authentication Information]")
    display("Auth Date", format_date(auth_time))
    display("Last Refresh", format_date(auth.get("last_refresh")))
    display("Issued Date", format_date(issued_at))
    display("Expiration Date", format_date(expires_at))

    if isinstance(expires_at, (int, float)):
        remaining = expires_at - datetime.now(timezone.utc).timestamp()

        display("Remaining", f"{max(0, remaining / 86400):.2f} days")
        display("Status", "NOT EXPIRED" if remaining > 0 else "EXPIRED")
    else:
        display("Remaining", "Unknown")
        display("Status", "Unknown")

    display("Refresh Token",
            "Available" if tokens.get("refresh_token") else "Unavailable")

    print("=" * 60)


if __name__ == "__main__":
    main()