#!/usr/bin/env python3
"""Deletes every *.ipk in a directory except the newest version of each
package, so the feed only ever hosts the latest release of a plugin (older
versions remain available as GitHub release assets on the source repo).

Usage: prune_old_versions.py <directory>

Version parsing: numeric dotted segments are compared numerically (0.2.0 >
0.10.1 > 0.9.9), anything else falls back to plain string comparison of the
whole version string.
"""
import re
import sys
from pathlib import Path

IPK_RE = re.compile(r"^(?P<package>.+)_(?P<version>[^_]+)_(?P<arch>[^_]+)\.ipk$")


def versionKey(version):
	key = []
	for segment in re.split(r"[.\-+~]", version):
		if segment.isdigit():
			key.append((1, int(segment), ""))
		else:
			key.append((0, 0, segment))
	return key


def main():
	directory = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
	latest = {}
	for ipkPath in sorted(directory.glob("*.ipk")):
		match = IPK_RE.match(ipkPath.name)
		if not match:
			continue
		version = match.group("version")
		current = latest.get(match.group("package"))
		if current is None or versionKey(version) > versionKey(current[0]):
			latest[match.group("package")] = (version, ipkPath)
	obsolete = []
	for ipkPath in directory.glob("*.ipk"):
		match = IPK_RE.match(ipkPath.name)
		if match and ipkPath != latest[match.group("package")][1]:
			obsolete.append(ipkPath)
	for ipkPath in sorted(obsolete):
		ipkPath.unlink()
		print(f"Deleted {ipkPath.name}.")
	print(f"Kept {len(latest)} package(s).")


if __name__ == "__main__":
	main()
