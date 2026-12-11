"""Package tracked project files and portable history with verified checksums."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "economic-prosperity-longevity-2019/"


def verify_archive(path: Path) -> int:
    """Check every stored byte against the archive manifest without extracting."""
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Archive CRC validation failed")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Archive contains duplicate entries")
        manifest_name = PREFIX + "archive_manifest.json"
        manifest = json.loads(archive.read(manifest_name))
        expected = {PREFIX + name for name in manifest["files"]} | {manifest_name}
        if set(names) != expected:
            raise ValueError("Archive entries do not match its manifest")
        for name, info in manifest["files"].items():
            content = archive.read(PREFIX + name)
            if len(content) != info["bytes"] or hashlib.sha256(content).hexdigest() != info["sha256"]:
                raise ValueError(f"Archive checksum mismatch: {name}")
    return len(manifest["files"])


def create_archive(root: Path, paths: list[str], output: Path, commit: str) -> int:
    """Include the supplied repository files and a manifest of their content."""
    manifest = {"git_commit": commit, "files": {}}
    root = root.resolve()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(paths):
            path = root / name
            if not path.resolve().is_relative_to(root) or ".git" in path.parts:
                raise ValueError(f"Unexpected repository path: {name}")
            if path.resolve() == output.resolve():
                raise ValueError("The archive cannot contain itself")
            content = path.read_bytes()
            manifest["files"][name] = {
                "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(),
            }
            archive.writestr(PREFIX + name, content)
        archive.writestr(PREFIX + "archive_manifest.json", json.dumps(manifest, indent=2) + "\n")
    return verify_archive(output)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "project_bundle.zip")
    parser.add_argument("--verify", type=Path, help="Verify an existing archive only")
    args = parser.parse_args()
    if args.verify:
        count = verify_archive(args.verify)
        print(f"PASS: {count} packaged files verified.")
        return
    if git("status", "--porcelain"):
        parser.error("Commit or review outstanding changes before packaging a release.")
    paths = [name for name in git("ls-files", "-z").split("\0") if name]
    commit = git("rev-parse", "HEAD")
    bundle = ROOT / "project_history.bundle"
    git("bundle", "create", str(bundle), "main", "HEAD")
    count = create_archive(ROOT, paths + [bundle.name], args.output, commit)
    print(f"PASS: {count} files and portable Git history packaged at commit {commit[:7]}.")
    print(args.output)


if __name__ == "__main__":
    main()
