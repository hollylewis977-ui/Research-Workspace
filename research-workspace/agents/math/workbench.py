"""Run the host examples or restore a standalone mathematics workspace."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "artifacts/math/framework"
UPSTREAM = ROOT / "evidence/math/upstream.tar.gz"
LOCAL = ROOT / "artifacts/math/restore/workspace.zip"
GIT_SNAPSHOT = LOCAL.with_name("git.zip")
UPSTREAM_SHA = "2a6f213ff3cd39b48e51ade5a7e5c155065a21ca04cc7999d31c397541d860df"
LOCAL_SHA = "c375d67327b30c46a24f4c0d85b755b952adb6dfde2d42718ee12d4e448b7cc5"
GIT_SHA = "e9dfe69167901a8df991e07c58392398ca0f3e7f06bb41a5557176269c8535c3"
LAYOUT = Path(__file__).with_name("layout.json")


def modules():
    """Map original file names to the installed files, preserving each subtree."""
    locations = json.loads(LAYOUT.read_text(encoding="utf-8"))
    result = {}
    for original, location in locations.items():
        source = ROOT / location
        if source.is_file():
            result[original] = source
        elif source.is_dir():
            for file in source.rglob("*"):
                if file.is_file() and "__pycache__" not in file.parts and file.suffix != ".pyc":
                    result[original + "/" + file.relative_to(source).as_posix()] = file
        else:
            raise ValueError(f"Missing mathematics module: {source}")
    return result


def verify_modules(tree=None):
    installed = modules()
    if hashlib.sha256(UPSTREAM.read_bytes()).hexdigest() != UPSTREAM_SHA:
        raise ValueError("Original mathematics distribution checksum mismatch")
    with tarfile.open(UPSTREAM) as snapshot:
        members = {m.name: m for m in snapshot if m.isfile()}
        if installed.keys() != members.keys():
            raise ValueError(f"Mathematics file list differs: {sorted(installed.keys() ^ members.keys())}")
        for name, member in members.items():
            data = installed[name].read_bytes()
            if data != snapshot.extractfile(member).read():
                raise ValueError(f"Mathematics file differs from the original: {installed[name]}")
            if tree is not None:
                target = tree / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                target.chmod(member.mode)
    return len(installed)


def restore(destination, edition):
    destination = destination.resolve()
    if destination.exists():
        raise ValueError(f"Choose a new directory; this one exists: {destination}")
    if any(destination.is_relative_to(ROOT / path) for path in json.loads(LAYOUT.read_text(encoding="utf-8")).values()):
        raise ValueError("Choose a destination outside the source modules")
    archives = {"integrated": [], "upstream": [(UPSTREAM, UPSTREAM_SHA)],
                "local": [(LOCAL, LOCAL_SHA)], "full": [(LOCAL, LOCAL_SHA), (GIT_SNAPSHOT, GIT_SHA)]}[edition]
    for archive, expected in archives:
        if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Snapshot checksum mismatch: {archive}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp:
        tree = Path(temp) / "workspace"
        if edition in ("local", "full"):
            for archive, _ in archives:
                with ZipFile(archive) as snapshot:
                    snapshot.extractall(tree)
        elif edition == "upstream":
            with tarfile.open(UPSTREAM) as snapshot:
                snapshot.extractall(tree, filter="data")
        else:
            verify_modules(tree)
        tree.rename(destination)
    return destination


def new_proof(project, topic, statement):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", project):
        raise ValueError("Invalid project ID")
    if not re.fullmatch(r"[a-z]+(?:-[a-z]+){0,2}", topic):
        raise ValueError("Use one to three lowercase words separated by hyphens for the topic ID")
    if not (ROOT / "projects" / project / "problem.md").is_file():
        raise ValueError(f"Unknown project: {project}. Create it first with the host new-project command.")
    destination = ROOT / "artifacts" / project / "proofs" / topic
    if destination.exists():
        raise ValueError(f"Proof already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        draft = Path(tmp) / "proof"
        shutil.copytree(ROOT / "templates/proof", draft)
        problem = draft / "problem.md"
        problem.write_text(problem.read_text(encoding="utf-8").replace(
            "{statement}", statement.strip() or "State the proposition and quantify its variables."
        ), encoding="utf-8")
        draft.rename(destination)
    return destination


def graphlab_python():
    """Match the native queue's environment order and locate a per-user Windows Conda."""
    if os.environ.get("CONDA_DEFAULT_ENV") == "graphlab":
        return ["python"]
    root = os.environ.get("CONDA_ROOT")
    if root:
        executable = Path(root) / ("Scripts/conda.exe" if os.name == "nt" else "bin/conda")
    else:
        name = "conda.exe" if os.name == "nt" else "conda"
        found = os.environ.get("CONDA_EXE") or shutil.which(name)
        executable = Path(found) if found else None
        if executable is None and os.name == "nt" and os.environ.get("LOCALAPPDATA"):
            executable = Path(os.environ["LOCALAPPDATA"]) / "miniforge3/Scripts/conda.exe"
    if executable and executable.is_file() and os.access(executable, os.X_OK):
        return [str(executable), "run", "--no-capture-output", "-n", "graphlab", "python"]
    print("Conda unavailable; using python3 from PATH (native queue fallback).", file=sys.stderr)
    return ["python3"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init", help="Open or initialize the native runtime directory")
    commands.add_parser("example", help="Run the host exact-arithmetic example")
    python = commands.add_parser("python", help="Run Python with the native graphlab environment selection")
    python.add_argument("arguments", nargs=argparse.REMAINDER, help="Place Python options after --")
    commands.add_parser("proof", help="Show the tree edge-count proof")
    commands.add_parser("verify", help="Compare every installed mathematics module with the original distribution")
    create = commands.add_parser("new-proof", help="Start a proof record in an existing host project")
    create.add_argument("project")
    create.add_argument("topic")
    create.add_argument("--statement", default="")
    export = commands.add_parser("restore", help="Rebuild a workspace in a new directory")
    export.add_argument("destination", type=Path)
    export.add_argument("--edition", choices=["integrated", "upstream", "local", "full"], default="integrated")
    args = parser.parse_args()
    try:
        if args.action == "restore":
            print(restore(args.destination, args.edition))
        elif args.action == "new-proof":
            print(new_proof(args.project, args.topic, args.statement))
        elif args.action == "verify":
            print(f"Verified {verify_modules()} original files across the host modules.")
        elif args.action == "init":
            if not ENGINE.exists():
                try:
                    restore(ENGINE, "integrated")
                except (OSError, ValueError):
                    if not (ENGINE / "queue.sh").is_file():
                        raise
            if not (ENGINE / "queue.sh").is_file():
                raise ValueError(f"Existing directory has no native queue: {ENGINE}")
            print(ENGINE)
        elif args.action == "proof":
            print((ROOT / "examples/tree-edge-count/notes/proof.md").read_text(encoding="utf-8"))
        elif args.action == "python":
            arguments = args.arguments[1:] if args.arguments[:1] == ["--"] else args.arguments
            return subprocess.run(graphlab_python() + arguments).returncode
        else:
            script = ROOT / "examples/math-paper-skills/check_examples.py"
            check = ("import os, platform, runpy, sys; "
                     "print('Math runtime:', os.getenv('CONDA_DEFAULT_ENV', 'PATH fallback'), "
                     "platform.python_version(), sys.executable, flush=True); "
                     "runpy.run_path(sys.argv[1], run_name='__main__')")
            return subprocess.run(graphlab_python() + ["-I", "-B", "-X", "utf8", "-c", check, str(script)],
                                  cwd=ROOT).returncode
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
