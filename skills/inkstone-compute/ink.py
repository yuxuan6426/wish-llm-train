"""Portable InkStone (Intern Discovery) CLI wrapper.

Credentials are read from DISCOVERY_ACCESS_KEY / DISCOVERY_SECRET_KEY (process env or
Windows HKCU Environment) and passed only to the official discovery-ctl login command.
Locate discovery-ctl via DISCOVERY_CTL_PATH, ./bin/discovery-ctl(.exe), or PATH.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_SHA256 = "f591c22673ae60fe7300e1ecf292f443d45905cf52803fb8faf0bdef673cf0c6"


def require(ok, msg: str) -> None:
    if not ok:
        raise RuntimeError(msg)


def resolve_cli() -> Path:
    here = Path(__file__).resolve().parent
    cands = []
    if os.getenv("DISCOVERY_CTL_PATH"):
        cands.append(Path(os.environ["DISCOVERY_CTL_PATH"]))
    cands.extend([
        here / "bin" / ("discovery-ctl.exe" if sys.platform == "win32" else "discovery-ctl"),
        Path("D:/SkillWorkspaces/inkstone-compute/bin/discovery-ctl.exe"),
    ])
    found = shutil.which("discovery-ctl")
    if found:
        cands.append(Path(found))
    for p in cands:
        if p.is_file():
            return p
    raise RuntimeError("discovery-ctl not found. Download from Intern Discovery CLI page and set DISCOVERY_CTL_PATH or add to PATH.")


def config_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "inkstone-compute"
    return Path.home() / ".config" / "inkstone-compute"


def read_secret(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                val = str(winreg.QueryValueEx(h, name)[0]).strip()
        except OSError:
            val = ""
    require(bool(val), f"missing environment variable {name}")
    return val


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def invoke(args, login: bool = False):
    exe = resolve_cli()
    if os.getenv("DISCOVERY_CTL_SKIP_HASH") != "1":
        expected = os.getenv("DISCOVERY_CTL_SHA256", DEFAULT_SHA256).strip().lower()
        if sys.platform == "win32" and expected:
            require(digest(exe) == expected, "discovery-ctl SHA-256 mismatch; verify binary or set DISCOVERY_CTL_SHA256")
    cfg = config_dir()
    cfg.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("DISCOVERY_")}
    cmd = [str(exe), "--config-dir", str(cfg), "--format", "json", *args]
    if login:
        for name in ("DISCOVERY_ACCESS_KEY", "DISCOVERY_SECRET_KEY"):
            cmd.extend([name, read_secret(name)])
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, timeout=45 if login or "log" in args else 600, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise RuntimeError("CLI timeout. Check task list before any retry.") from None
    if login:
        require(r.returncode == 0, "AK/SK login failed")
        return {"authenticated": True}
    if not r.returncode and tuple(args[:2]) == ("training", "log"):
        return {"lines": [json.loads(line).get("content", "") for line in r.stdout.splitlines() if line.strip()]}
    try:
        d = json.loads(r.stdout or r.stderr)
    except ValueError:
        raise RuntimeError("No JSON response. Check status before retry.") from None
    if r.returncode or d.get("success") is False:
        err = d.get("error", {})
        if err.get("code") == "UNAUTHORIZED":
            raise RuntimeError("Run auth then check task list")
        if "entitlement" in str(err):
            raise RuntimeError("Accelerator entitlement pending or missing")
        raise RuntimeError("CLI failed: " + str(err.get("code", "unknown")) + " " + str(err.get("request_id", "")))
    require(not d.get("failed"), "partial file transfer")
    return d


def call(*args):
    return invoke(args)


def show(x) -> None:
    print(json.dumps(x, ensure_ascii=False), flush=True)


def lookup(name: str):
    return [x for x in call("training", "list", "--keyword", name, "--page-size", "1000")["list"] if x["name"] == name]


def validate(name: str) -> None:
    require(bool(re.fullmatch(r"[a-z][a-z0-9-]{2,30}", name)), "choose a unique lower-case name")


def submit(name: str, rid: str, mid: str, seconds: str, cmd: str):
    validate(name)
    require(int(seconds) >= 60 and cmd.strip(), "invalid duration or command")
    require(not lookup(name), "task name exists")
    rows = call("training", "resource")["resources"]
    spec = next((s for s in rows if str(s["id"]) == rid and any(str(m["id"]) == mid for m in s["mirrors"])), None)
    require(spec, "invalid resource/mirror pair")
    require(any(x.startswith("/" + name + "/") for x in call("clouddisk", "info")["file_paths"]), "missing cloud folder")
    show({"name": name, "rate": spec["calc_point_per_hour"], "seconds": seconds})
    d = call(
        "training", "create",
        "--name", name, "--code-from", "cloud_disk", "--code-path", "/" + name,
        "--start-cmd", cmd, "--resource-id", rid, "--mirror-id", mid,
        "--expect-run-duration", seconds,
    )
    require(d.get("created"), "creation unconfirmed")
    for _ in range(10):
        rows = lookup(name)
        if len(rows) == 1:
            return {"id": rows[0]["id"], "name": name}
        time.sleep(3)
    raise RuntimeError("Check find before retrying")


def main(op: str, *a: str):
    if op == "auth":
        return invoke(["login", "--auth-type", "aksk"], True)
    if op == "info":
        d = call("clouddisk", "info")
        return {k: d[k] for k in ["total_quota", "free_quota"]}
    if op == "resources":
        return [
            {k: s[k] for k in ("id", "config_name", "calc_point_per_hour", "arch_name")}
            | {"images": [(x["id"], x["mirror_name"]) for x in s["mirrors"]]}
            for s in call("training", "resource")["resources"]
        ]
    if op == "put":
        src = Path(a[0]).resolve(strict=True)
        validate(src.name)
        require(src.is_dir() and "," not in str(src), "stage a folder")
        files = list(src.rglob("*"))
        require(
            files and all(not (p.is_symlink() or p.is_junction() or p.name.startswith(".") or p.suffix.lower() in (".pem", ".key")) for p in files),
            "check staged files",
        )
        require(not any(x.startswith("/" + src.name + "/") for x in call("clouddisk", "info")["file_paths"]), "remote folder exists")
        return call("clouddisk", "upload", "--local", str(src), "--remote-path", "/")
    if op == "get":
        remote, dest = a
        require(remote.startswith("/") and ".." not in remote and "," not in remote and remote != "/", "invalid cloud path")
        Path(dest).mkdir(parents=True, exist_ok=False)
        return call("clouddisk", "download", "--remote-path", remote, "--output", str(Path(dest).resolve()))
    if op == "find":
        return [{k: x.get(k) for k in ("id", "name", "status", "used_points", "run_duration")} for x in lookup(a[0])]
    if op == "submit":
        return submit(*a)
    if op == "wait":
        task, seconds = a
        require(task.isdigit() and int(seconds) > 0, "wait ID seconds")
        until = time.monotonic() + int(seconds)
        previous = None
        while True:
            d = call("training", "status", "--id", task)
            st = d["status"]
            if st in ("finished", "failed", "stopped"):
                return d
            if previous != st:
                show(d)
                previous = st
            remaining = until - time.monotonic()
            require(remaining > 0, "monitor timeout, remote job may still be active")
            time.sleep(min(20, remaining))
    if op in ("status", "stop", "log"):
        require(len(a) == 1 and a[0].isdigit(), "numeric task ID required")
        return call("training", op, "--id", a[0])
    raise RuntimeError("auth info resources put get find submit status wait log stop")


if __name__ == "__main__":
    try:
        show(main(*sys.argv[1:]))
    except Exception as e:
        sys.exit(str(e) if type(e) is RuntimeError else type(e).__name__)
