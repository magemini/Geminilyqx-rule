#!/usr/bin/env python3
"""Sync selected QuantumultX rules from mingforge (Ordiluna) into rules/.

Upstream is the mingforge/ios-rules GitHub repository (site:
https://mingforge.github.io/). Direct raw links are recorded in
sources.json. This script fetches each link, validates it looks like a
Quantumult X rule list, compares SHA-256 against index.json, and only rewrites
files whose content changed. A failed fetch keeps the last good file.
index.json is only rewritten when something changed (or it does not yet
describe the mingforge source), so a no-change run leaves the tree clean.
"""

import hashlib
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "sources.json"
INDEX_OUT = ROOT / "index.json"
RULES_DIR = ROOT / "rules"
SOURCE = "https://mingforge.github.io/"
USER_AGENT = "Geminilyqx-rule-sync/1.0 (+https://github.com/magemini/Geminilyqx-rule)"


def fetch(url: str, retries: int = 2) -> bytes:
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status != 200:
                    raise ValueError(f"HTTP {resp.status}")
                return resp.read()
        except Exception as err:  # noqa: BLE001 - report and retry
            last_err = err
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
    raise last_err


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def rule_lines(data: bytes) -> list:
    text = data.decode("utf-8")  # raises on non-UTF-8
    if "<html" in text[:512].lower():
        raise ValueError("response looks like HTML, not a rule list")
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def looks_like_rule_list(lines: list) -> bool:
    markers = (
        "HOST,", "HOST-SUFFIX,", "HOST-KEYWORD,", "HOST-WILDCARD,",
        "IP-CIDR,", "IP6-CIDR,", "IP-ASN,", "USER-AGENT,", "GEOIP,",
    )
    return any(line.startswith(markers) for line in lines)


def main() -> int:
    if os.environ.get("GITHUB_ACTIONS"):
        # Sync runs from the scheduled job outside CI; the workflow in
        # this repo is kept as a no-op so the two never race to commit.
        print("skip: sync runs outside CI")
        return 0
    sources_doc = load_json(SOURCES_FILE, {})
    sources = sources_doc.get("rules", [])
    if not sources:
        print("sources.json has no rules", file=sys.stderr)
        return 1

    previous_doc = load_json(INDEX_OUT, {})
    previous = {r["name"]: r for r in previous_doc.get("rules", [])}
    source_changed = previous_doc.get("source") != SOURCE
    RULES_DIR.mkdir(exist_ok=True)

    results = []
    changed_names = []
    failed_names = []
    for source in sources:
        name = source["name"]
        url = source["url"]
        prev = previous.get(name, {})
        target = RULES_DIR / f"{name}.list"
        entry = {
            "name": name,
            "file": f"rules/{name}.list",
            "upstream_url": url,
            "bytes": prev.get("bytes"),
            "rule_count": prev.get("rule_count"),
            "content_sha256": prev.get("content_sha256"),
            "status": "ok",
        }
        try:
            data = fetch(url)
            lines = rule_lines(data)
            if not lines or not looks_like_rule_list(lines):
                raise ValueError("response does not look like a Quantumult X rule list")
        except Exception as err:  # noqa: BLE001
            entry["status"] = "fetch_failed_kept_previous"
            entry["error"] = str(err)
            failed_names.append(name)
            print(f"{name}: fetch failed ({err}); keeping previous file")
            results.append(entry)
            continue

        sha = hashlib.sha256(data).hexdigest()
        entry["bytes"] = len(data)
        entry["rule_count"] = len(lines)
        entry["content_sha256"] = sha
        if sha != prev.get("content_sha256") or not target.exists():
            tmp = target.with_suffix(".list.tmp")
            tmp.write_bytes(data)
            tmp.replace(target)
            changed_names.append(name)
            print(f"{name}: updated ({len(data)} bytes, {len(lines)} rules)")
        else:
            print(f"{name}: unchanged ({len(lines)} rules)")
        results.append(entry)
        time.sleep(0.3)  # be gentle with the upstream host

    if changed_names or failed_names or source_changed or not INDEX_OUT.exists():
        output = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source": SOURCE,
            "upstream_repo": sources_doc.get("upstream_repo"),
            "rules": results,
        }
        INDEX_OUT.write_text(
            json.dumps(output, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    else:
        print("index.json unchanged")

    print(f"changed: {', '.join(changed_names) if changed_names else 'none'}")
    if failed_names:
        print(f"failed: {', '.join(failed_names)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
