#!/usr/bin/env python3
"""Sync the 6 MagicRule rules into QX/ and Loon/ formats.

- Downloads each rule from its upstream artifact URL.
- Writes QuantumultX syntax into QX/<Name>.list and Loon syntax into
  Loon/<Name>.list (first-field mapping only; policy and flags such as
  no-resolve are preserved verbatim).
- Exits non-zero if any upstream download fails, so the scheduled
  GitHub Action shows a failure instead of committing a partial sync.

Run locally:  python3 scripts/sync.py        (from the repo root)
Run in CI:    see .github/workflows/sync-rules.yml

Upstream artifact URLs are pinned per rule. If MagicRule changes an
artifact file name, the download will 404 here and the Action fails
loudly; update SOURCES below with the new URL from the rule's page.
"""
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

QX2LOON = {
    "HOST-SUFFIX": "DOMAIN-SUFFIX",
    "HOST": "DOMAIN",
    "HOST-KEYWORD": "DOMAIN-KEYWORD",
    "HOST-WILDCARD": "DOMAIN-WILDCARD",
    "IP-CIDR": "IP-CIDR",
    "IP6-CIDR": "IP-CIDR6",
    "IP-ASN": "IP-ASN",
    "USER-AGENT": "USER-AGENT",
}
LOON2QX = {v: k for k, v in QX2LOON.items()}

SOURCES = {
    "APNs": "https://rule2-ze9.pages.dev/data/_shared/artifacts/Apple_APNs_rules_2f388ff1dd8858d3.list",
    "Cloudflare": "https://magicrule.pages.dev/data/_shared/artifacts/Cloudflare_rules_037606232d01b7f1.list",
    "IMDB": "https://magicrule.pages.dev/data/_shared/artifacts/IMDB_rules_876937fa2a2f6cf0.list",
    "TMDB": "https://magicrule.pages.dev/data/_shared/artifacts/TMDB_rules_d00882ae2eb614a3.list",
    "TestFlight": "https://magicrule.pages.dev/data/_shared/artifacts/TestFlight_rules_a3b1007f9229dd64.list",
    "Vercel": "https://magicrule.pages.dev/data/_shared/artifacts/Vercel_rules_312ec5423618f477.list",
    "AIGC": "https://raw.githubusercontent.com/Rabbit-Spec/Surge/Master/Rules/AIGC.list",
}

# Rules synced to only one format (default: both QX and Loon).
FORMATS = {
    "AIGC": ["Loon"],
}

# Extra rules appended on every sync (Loon syntax). An extra is skipped
# when its value is already in the upstream file, so they never duplicate.
EXTRAS = {
    "AIGC": [
        "DOMAIN-SUFFIX,meta.com",
        "DOMAIN,hatch-api.meta.ai",
        "DOMAIN,auth.meta.com",
    ],
}


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def download(url: str) -> str:
    last_exc = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT, "Accept": "text/plain,*/*"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                return resp.read().decode("utf-8")
        except Exception as e:  # noqa: BLE001 - retry, then report
            last_exc = e
            if attempt < 2:
                time.sleep(5)
    # Fallback: curl handles proxies / TLS stacks that urllib cannot,
    # and it is preinstalled on ubuntu-latest runners.
    curl = shutil.which("curl")
    if curl:
        try:
            out = subprocess.run(
                [curl, "-fsSL", "--max-time", "30", "-A", USER_AGENT, url],
                capture_output=True,
                timeout=40,
            )
            if out.returncode == 0 and out.stdout:
                return out.stdout.decode("utf-8")
            last_exc = RuntimeError(
                f"curl exit {out.returncode}: "
                f"{out.stderr.decode('utf-8', 'replace')[:200]}"
            )
        except Exception as e:  # noqa: BLE001 - report below
            last_exc = e
    raise RuntimeError(f"after 3 attempts + curl fallback: {last_exc}")


def parse(text: str, name: str):
    updated = ""
    rules = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = re.match(r"#\s*UPDATED:\s*(.+)", line)
            if m:
                updated = m.group(1).strip()
            continue
        rules.append(line)
    if not rules:
        raise ValueError(f"{name}: no rule lines in upstream file")
    return updated, rules


def convert(rules, mapping):
    out, unknown = [], set()
    for line in rules:
        parts = line.split(",")
        t = parts[0].strip()
        if t in mapping:
            parts[0] = mapping[t]
        else:
            unknown.add(t)
        out.append(",".join(parts))
    return out, unknown


def counts_of(rules):
    c = {}
    for line in rules:
        t = line.split(",", 1)[0]
        c[t] = c.get(t, 0) + 1
    return c


def render(name, source, updated, fmt, rules, extra_note=""):
    lines = [
        f"# NAME: {name}",
        f"# SOURCE: {source}",
        f"# UPDATED: {updated}",
        f"# FORMAT: {fmt}",
        "# NOTE: auto-generated by scripts/sync.py, do not edit manually",
    ]
    if extra_note:
        lines.append(f"# EXTRAS: {extra_note}")
    for t in sorted(counts_of(rules)):
        lines.append(f"# {t}: {counts_of(rules)[t]}")
    return "\n".join(lines + ["", *rules]) + "\n"


def main() -> int:
    failed = False
    for name, url in SOURCES.items():
        try:
            updated, rules = parse(download(url), name)
        except Exception as e:  # noqa: BLE001 - report and continue with others
            print(f"FAIL {name}: {url} -> {e}")
            failed = True
            continue
        first = rules[0].split(",", 1)[0]
        src_fmt = "QuantumultX" if first.startswith("HOST") or first == "IP6-CIDR" else "Loon"
        if src_fmt == "QuantumultX":
            qx_rules, u1 = convert(rules, {k: k for k in QX2LOON})
            loon_rules, u2 = convert(rules, QX2LOON)
        else:
            qx_rules, u1 = convert(rules, LOON2QX)
            loon_rules, u2 = convert(rules, {k: k for k in LOON2QX})
        if u1 or u2:
            print(f"WARN {name}: unknown types kept as-is: {sorted(u1 | u2)}")
        formats = FORMATS.get(name, ["QuantumultX", "Loon"])
        extra_note = ""
        extras = EXTRAS.get(name, [])
        if extras and "Loon" in formats:
            have = {r.split(",", 1)[1].strip() for r in loon_rules}
            added = [e for e in extras if e.split(",", 1)[1] not in have]
            if added:
                loon_rules = loon_rules + added
                extra_note = (
                    f"{len(added)} rules appended from EXTRAS in scripts/sync.py: "
                    + ", ".join(e.split(",", 1)[1] for e in added)
                )
                print(f"  + {len(added)} extra rules appended")
        if "QuantumultX" in formats:
            (ROOT / "QX").mkdir(exist_ok=True)
            (ROOT / "QX" / f"{name}.list").write_text(
                render(name, url, updated, "QuantumultX", qx_rules), encoding="utf-8"
            )
        if "Loon" in formats:
            (ROOT / "Loon").mkdir(exist_ok=True)
            (ROOT / "Loon" / f"{name}.list").write_text(
                render(name, url, updated, "Loon", loon_rules, extra_note), encoding="utf-8"
            )
        print(f"OK {name}: {len(rules)} rules (src={src_fmt})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
