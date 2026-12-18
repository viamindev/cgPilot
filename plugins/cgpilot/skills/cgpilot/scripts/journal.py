#!/usr/bin/env python3
"""Sync the English experience journal with a dedicated private GitHub repository."""
import base64
import hashlib
import json
import re
import tempfile
import subprocess
import sys
from pathlib import Path


LIMIT = 256 * 1024


def validate(data):
    if len(data) > LIMIT or b"\0" in data or not data.decode("utf-8").strip():
        raise ValueError("Expected a nonempty UTF-8 journal up to 256 KiB.")


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def confirm(repo, request, expected=None):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo):
        raise ValueError("Use the GitHub OWNER/REPO name.")
    info = request("repos/" + repo)
    if not (info and info["private"] is True and info["visibility"] == "private"
            and not info["fork"] and info["permissions"]["admin"] is True
            and info["full_name"].casefold() == repo.casefold()):
        raise ValueError("Choose a private, non-fork GitHub repository you administer.")
    if expected is not None and info["id"] != expected:
        raise ValueError("Repository ID changed. Sync stopped.")
    return info["id"]


def save(path, data, previous):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        staged = Path(tmp) / "new"
        staged.write_bytes(data)
        staged.chmod(0o600)
        if path.is_symlink() or (path.read_bytes() if path.exists() else None) != previous:
            raise ValueError("Local file changed during sync. Retry after reviewing the edits.")
        staged.replace(path)


def run(root, args, request):
    if args not in (["pull"], ["push"], ["disconnect"]) and not (len(args) == 2 and args[0] == "connect"):
        raise ValueError("Usage: journal.py connect OWNER/REPO | pull | push | disconnect")
    command = args[0]
    state = root / ".journal-sync.json"
    note = root / "Experience.md"
    folder = root.resolve()
    if root.is_symlink() or any((p / ".git").exists() for p in (folder, *folder.parents)):
        raise ValueError("Keep the journal in its own folder outside a Git checkout.")
    for path in (note, state):
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError("Expected unlinked regular files.")
    if command == "connect":
        if state.exists():
            raise ValueError("Already connected. Disconnect before changing destinations.")
        identity = confirm(args[1], request)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        config = {"repo": args[1], "id": identity, "base": None}
        save(state, json.dumps(config).encode(), None)
        return "Connected. No journal transferred."

    if command == "disconnect":
        state.unlink(missing_ok=True)
        return "Local only. Journal and any remote history preserved."
    if not state.exists():
        return "Local only. No sync configured."
    previous = state.read_bytes()
    config = json.loads(previous)
    confirm(config["repo"], request, config["id"])
    endpoint = "repos/" + config["repo"] + "/contents/Experience.md"
    local = remote = None
    if note.exists():
        if note.stat().st_size > LIMIT:
            raise ValueError("Local journal exceeds 256 KiB.")
        local = note.read_bytes()
        validate(local)
    elif command == "push":
        raise ValueError("No local journal to upload.")
    item = request(endpoint)
    if item is not None:
        if item["type"] != "file" or item["encoding"] != "base64" or item.get("target"):
            raise ValueError("Unexpected remote file.")
        remote = base64.b64decode("".join(item["content"].split()), validate=True)
        validate(remote)
    if local == remote:
        result = "Already current."
    elif digest(local) != config["base"] and digest(remote) != config["base"]:
        raise ValueError("Conflict. Compare the local and remote journals before continuing.")
    elif command == "pull":
        if digest(local) != config["base"]:
            return "Local changes pending. No download needed."
        if remote is None:
            return "No remote journal. Local file unchanged."
        save(note, remote, local)
        local = remote
        result = "Downloaded journal."
    else:
        if digest(remote) != config["base"]:
            raise ValueError("Remote changed. Pull before uploading.")
        body = {"message": "Update personal experience journal",
                "content": base64.b64encode(local).decode()}
        if item:
            body["sha"] = item["sha"]
        confirm(config["repo"], request, config["id"])
        if state.read_bytes() != previous or note.is_symlink() or note.read_bytes() != local:
            raise ValueError("Local files changed before upload. Retry after reviewing the edits.")
        created = request(endpoint, body)
        if not created["content"]["sha"]:
            raise ValueError("Upload not confirmed. Check the remote journal.")
        result = "Uploaded journal."
    config["base"] = digest(local)
    updated = json.dumps(config).encode()
    if updated != previous:
        save(state, updated, previous)
    return result


def github(path, body=None):
    cmd = ["gh", "api", "--hostname", "github.com", path]
    if body is not None:
        cmd.extend(["--method", "PUT", "--input", "-"])
    result = subprocess.run(cmd, input=json.dumps(body).encode() if body else b"",
                            capture_output=True, timeout=25)
    if result.returncode:
        if body is None and path.endswith("/contents/Experience.md") and b"HTTP 404" in result.stderr:
            return None
        raise ValueError("GitHub request failed. Check connectivity, gh authentication and remote changes.")
    return json.loads(result.stdout)


if __name__ == "__main__":
    try:
        folder = Path.home() / "Documents" / "Codex" / "cgPilot"
        print(run(folder, sys.argv[1:], github))
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Journal sync stopped: {exc}")
    except (KeyError, TypeError, AttributeError):
        sys.exit("Journal sync stopped: invalid configuration or GitHub response.")
