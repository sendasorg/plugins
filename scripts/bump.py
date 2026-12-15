#!/usr/bin/env python3
"""Find plugins whose repository has a newer release tag than the one pinned.

Reads both marketplace files, looks up each plugin's tags with `git ls-remote`,
and for every plugin with a newer release prints one JSON line:
{"name", "url", "path", "old_ref", "old_sha", "new_ref", "new_sha"},
with old_sha null when the plugin is pinned only to a tag.
With --apply NAME NEW_REF NEW_SHA it rewrites that plugin's ref (and sha, when
it is pinned to one) in both files instead. Standard library only.
"""
import json
import os
import re
import subprocess
import sys

CLAUDE = ".claude-plugin/marketplace.json"
CODEX = ".agents/plugins/marketplace.json"
VERSION = re.compile(r"^(?P<prefix>.*?)(?P<version>\d+(?:\.\d+)*)$")


def plugins():
    with open(CLAUDE) as f:
        for plugin in json.load(f)["plugins"]:
            source = plugin["source"]
            if source.get("source") == "github":
                url = f"https://github.com/{source['repo']}.git"
            else:
                url = source.get("url")
            if url and source.get("ref"):
                yield plugin["name"], url, source.get("path", ""), source["ref"], source.get("sha")


def tags(url):
    """Tag name -> commit it points to, annotated tags dereferenced."""
    out = subprocess.run(["git", "ls-remote", "--tags", url], capture_output=True, text=True,
                         env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if out.returncode != 0:
        return None
    found, peeled = {}, {}
    for line in out.stdout.splitlines():
        sha, ref = line.split("\t")
        name = ref.removeprefix("refs/tags/")
        if name.endswith("^{}"):
            peeled[name[:-3]] = sha
        else:
            found[name] = sha
    found.update(peeled)
    return found


def newest(ref, available):
    """The highest release tag with the same prefix as ref, if newer than ref."""
    match = VERSION.match(ref)
    if not match:
        return None
    prefix = match["prefix"]
    key = lambda v: tuple(int(n) for n in v.split("."))
    best = key(match["version"]), ref
    for name in available:
        candidate = VERSION.match(name)
        if candidate and candidate["prefix"] == prefix and key(candidate["version"]) > best[0]:
            best = key(candidate["version"]), name
    return best[1] if best[1] != ref else None


def check():
    for name, url, path, ref, pinned in plugins():
        available = tags(url)
        if available is None:
            print(f"skip {name}: can't list tags at {url}", file=sys.stderr)
            continue
        new = newest(ref, available)
        if new:
            print(json.dumps({"name": name, "url": url, "path": path, "old_ref": ref,
                              "old_sha": pinned,
                              "new_ref": new, "new_sha": available[new]}))


def apply(name, new_ref, new_sha):
    # The Claude Code file is written as json.dump with two-space indents
    with open(CLAUDE) as f:
        claude = json.load(f)
    for plugin in claude["plugins"]:
        if plugin["name"] == name:
            plugin["source"]["ref"] = new_ref
            if "sha" in plugin["source"]:
                plugin["source"]["sha"] = new_sha
    with open(CLAUDE, "w") as f:
        f.write(json.dumps(claude, indent=2, ensure_ascii=False) + "\n")
    # The Codex file keeps one line per source, so it's edited in place
    with open(CODEX) as f:
        text = f.read()
    start = text.index(f'"name": "{name}"')
    end = text.find('"name": "', start + 1)
    end = len(text) if end == -1 else end
    block = re.sub(r'"ref": "[^"]*"', f'"ref": "{new_ref}"', text[start:end], count=1)
    block = re.sub(r'"sha": "[0-9a-f]{40}"', f'"sha": "{new_sha}"', block, count=1)
    with open(CODEX, "w") as f:
        f.write(text[:start] + block + text[end:])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--apply"]:
        apply(*sys.argv[2:5])
    else:
        check()
