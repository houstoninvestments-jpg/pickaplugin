#!/usr/bin/env python3
"""Send the approved TinyLaunch maker notes. One email per allowlisted recipient."""
import datetime, json, os, sys, urllib.error, urllib.request

ROOT = "/workspace/pickaplugin"
KEY_PATH = os.path.join(ROOT, ".secrets/resend_api_key")
LOG_PATH = os.path.join(ROOT, "launch/resend-send-log.json")
DNC_PATH = os.path.join(ROOT, "launch/do-not-contact.json")
LAUNCH_URL = "https://tinylaunch.com/launch/29724-pickaplugin"

SHARED = """Thanks for being part of the catalog. PickAPlugin is on TinyLaunch today:

https://tinylaunch.com/launch/29724-pickaplugin

If you like the directory, an upvote helps. No pressure either way.

Best,
Aaron
PickAPlugin
https://pickaplugin.com
hello@pickaplugin.com"""

WAIVER = (
    "Aaron waived the 7-day rule on Dec 6, 2026 for this one TinyLaunch "
    "maker note only. Waiver does not change the cooldown rule for anything else."
)

RECIPIENTS = [
    {
        "key": "tinylaunch-upvote-ask-kling-ai",
        "name": "Weibiao Chen",
        "email": "wlain.cwb@gmail.com",
        "thread": "bc4f7668-9b70-4650-8529-dfb49bb77ef1",
        "subject": "Re: Correction request: refresh Kling AI plugin listings",
        "first_line": "Thanks again for the careful Kling AI corrections, and for checking the live pages.",
    },
    {
        "key": "tinylaunch-upvote-ask-allai-api",
        "name": "Jeff Urbanek",
        "email": "urbanek.jeff@gmail.com",
        "thread": "ccff14e2-5bd6-4bcc-a714-665588db6a17",
        "subject": "Re: Free MCP directory submission — All AI Data API",
        "first_line": "Thanks for the clear note on the default and full-catalog endpoints for All AI Data API.",
    },
    {
        "key": "tinylaunch-upvote-ask-nodemcp",
        "name": "NodeMCP",
        "email": "listing@nodemcp.dev",
        "thread": "fba9a4e7-cffc-4d5d-b30b-300d40a22259",
        "subject": "Re: Free listing inquiry: NodeMCP remote MCP server",
        "first_line": "Thanks for sending NodeMCP in, and for the clear write-up of the hosted server.",
    },
    {
        "key": "tinylaunch-upvote-ask-somnia",
        "name": "Liping C",
        "email": "cliping2077@gmail.com",
        "thread": "41ac3310-0268-4dc1-849c-abd0af4e4f70",
        "subject": "Re: Plugin submission: Somnia",
        "first_line": "Thanks for submitting Somnia, and for spelling out that memories stay local by default.",
    },
    {
        "key": "tinylaunch-upvote-ask-batchdata",
        "name": "Ivo Draginov",
        "email": "ivodraginov@batchservice.com",
        "thread": "7bd5c4ec-2c5a-4db5-a7fb-c03579a6517a",
        "subject": "Re: PITCH: BatchData plugin and MCP server listing request",
        "first_line": "Glad the BatchData page looked good to you.",
    },
    {
        "key": "tinylaunch-upvote-ask-copantry",
        "name": "CoPantry",
        "email": "info@copantry.com",
        "thread": "518cf570-486a-416c-9f96-989a5eacbf8c",
        "subject": "Re: CoPantry is listed on PickAPlugin",
        "first_line": "Glad the CoPantry write-up looked right, and thanks for the kind note.",
    },
    {
        "key": "tinylaunch-upvote-ask-improvado",
        "name": "Maksim",
        "email": "maksim.komiakov@improvado.io",
        "thread": "82736a90-16d7-45ba-8300-c1d8f96263eb",
        "subject": "Re: Free catalog submission: Improvado Codex plugin",
        "first_line": "Thanks for the host clarification on the Improvado listing.",
    },
    {
        "key": "tinylaunch-upvote-ask-magic-hour",
        "name": "Runbo / Magic Hour",
        "email": "runbo@magichour.ai",
        "thread": "757fe482-a0fb-40ab-94a8-b17b7bee6df8",
        "subject": "Re: Magic Hour setup guide for your listing",
        "first_line": "Thanks again for writing about the Magic Hour setup guide.",
    },
]

ALLOWED = {r["email"].lower() for r in RECIPIENTS}


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def check_launch_live():
    req = urllib.request.Request(
        LAUNCH_URL,
        headers={"User-Agent": "pickaplugin/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = resp.status
            final = resp.geturl()
            body = resp.read(200_000).decode("utf-8", "replace")
    except Exception as e:
        die(f"ABORT launch page fetch failed: {type(e).__name__}")
    # Next.js bundles a 404 template in the JS; require positive live signals.
    if status != 200 or "PickAPlugin" not in body or "29724" not in body:
        die(f"ABORT launch page not live status={status} url={final}")
    print(f"LAUNCH_OK status={status} url={final}")


def dnc_emails():
    data = json.load(open(DNC_PATH))
    emails = set()
    for entry in data.get("entries") or []:
        for e in entry.get("emails") or []:
            emails.add(str(e).strip().lower())
    return emails


def already_sent(log, key, email):
    want = email.lower()
    for e in log:
        typ = str(e.get("type") or "")
        k = str(e.get("key") or "")
        to = str(e.get("to") or e.get("email") or "").strip().lower()
        status = str(e.get("status") or "").lower()
        if status in ("error", "failed"):
            continue
        if typ == "tinylaunch-upvote-ask" and to == want:
            return e
        if k == key and to == want:
            return e
    return None


def save_log(log):
    tmp = LOG_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(log, f, indent=1)
        f.write("\n")
    os.replace(tmp, LOG_PATH)


def send_one(key_api, rec):
    text = rec["first_line"] + "\n\n" + SHARED
    if rec["email"].lower() not in ALLOWED:
        return {"status": "error", "error": "not on allowlist"}
    if rec["email"].lower() == "no-reply@copantry.com":
        return {"status": "error", "error": "refusing no-reply"}
    payload = {
        "from": "PickAPlugin <hello@pickaplugin.com>",
        "to": [rec["email"]],
        "reply_to": "hello@pickaplugin.com",
        "subject": rec["subject"],
        "text": text,
    }
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=body,
        headers={
            "Authorization": "Bearer " + key_api,
            "Content-Type": "application/json",
            "Idempotency-Key": f"pap-{rec['key']}-20261207",
            "User-Agent": "pickaplugin/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        return {"status": "sent", "id": data.get("id")}
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", "replace")
        if key_api in raw:
            raw = raw.replace(key_api, "[REDACTED_KEY]")
        return {"status": "error", "error": f"{err.code} {raw[:300]}"}
    except Exception as err:
        return {"status": "error", "error": f"{type(err).__name__}: {str(err)[:200]}"}


def main():
    check_launch_live()
    if not os.path.exists(KEY_PATH):
        die("ABORT missing resend key file")
    key_api = open(KEY_PATH).read().strip()
    if not key_api or len(key_api) < 20:
        die("ABORT resend key missing or too short")

    blocked = dnc_emails()
    log = json.load(open(LOG_PATH))
    now = datetime.datetime.now().isoformat(timespec="seconds")
    today = now[:10]
    results = []

    for rec in RECIPIENTS:
        email = rec["email"].lower()
        if email in blocked:
            results.append({"key": rec["key"], "to": rec["email"], "status": "skipped", "reason": "do-not-contact"})
            print(f"SKIP dnc {rec['name']} <{rec['email']}>")
            continue
        prior = already_sent(log, rec["key"], rec["email"])
        if prior:
            results.append({
                "key": rec["key"],
                "to": rec["email"],
                "status": "skipped",
                "reason": "already-sent",
                "id": prior.get("id"),
            })
            print(f"SKIP already-sent {rec['name']} <{rec['email']}> id={prior.get('id')}")
            continue
        out = send_one(key_api, rec)
        entry = {
            "key": rec["key"],
            "to": rec["email"],
            "email": rec["email"],
            "name": rec["name"],
            "subject": rec["subject"],
            "time": now,
            "date": today,
            "type": "tinylaunch-upvote-ask",
            "thread": rec["thread"],
            "cooldown_waiver": WAIVER,
            "status": out["status"],
        }
        if out.get("id"):
            entry["id"] = out["id"]
        if out.get("error"):
            entry["error"] = out["error"]
        log.append(entry)
        save_log(log)
        results.append({
            "key": rec["key"],
            "to": rec["email"],
            "name": rec["name"],
            "status": out["status"],
            "id": out.get("id"),
            "error": out.get("error"),
        })
        print(
            f"{out['status'].upper()} {rec['name']} <{rec['email']}> "
            f"{out.get('id') or out.get('error')}"
        )

    print("RESULTS_JSON " + json.dumps(results, ensure_ascii=True))


if __name__ == "__main__":
    main()
