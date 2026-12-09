#!/usr/bin/env python3
"""Check the plugin text's akka CLI commands and flags against a released CLI.

Each `akka ...` command in a code span or fenced block under plugins/ is walked
down the command tree of a released akka binary. A command word that the tree
does not contain is reported, and so is a long flag that the command does not
accept. Any problem makes the script exit 1.

The command tree comes from each command's own --help output. A command lists
its subcommands under "Available Commands"; it takes positional arguments when
its Usage line names one. Help must describe the requested command, because
cobra can print the parent's help and exit 0 for an unknown subcommand.

Usage:
  python3 bin/check-cli-compat.py               version from plugins/akka/cli-version
  python3 bin/check-cli-compat.py 3.0.86        a released version
  python3 bin/check-cli-compat.py --cli PATH    an akka binary already on disk

Released binaries are fetched from downloads.akka.io, where the CLI release
pipeline publishes them, and checked against that release's akka_checksums.txt.
The binary's own `akka version` must match the version being checked.

Ignore file (bin/cli-compat-ignore.txt): one `<plugin path> <item>` per line,
where item is a missing command or flag exactly as reported. Blank lines and
lines starting with # are skipped. An entry that matches nothing is an error.
"""

import argparse
import hashlib
import io
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
import zipfile

DOWNLOADS = "https://downloads.akka.io"
SUBCOMMAND_WORD = re.compile(r"^[a-z][a-z0-9-]*$")
USAGE_FILLERS = {"[command]", "[flags]", "[options]"}
MENTION_START = re.compile(r"(?<![\w./-])akka(?=\s)")
SEGMENT_END = re.compile(r"\|\||&&|\||;|\)|\s#")
CODE_SPAN = re.compile(r"`([^`]+)`")
FENCE = re.compile(r"^\s*(```|~~~)")
LONG_FLAG = re.compile(r"--([a-z][a-z0-9-]*)(=.*)?$")
PROSE_MENTION = re.compile(r"(?<![\w./-])akka\s+([a-z][a-z0-9-]*)")


class Node:
    def __init__(self, subcommands, takes_args, flags):
        self.subcommands = subcommands
        self.takes_args = takes_args
        # flag name -> whether the flag takes a value
        self.flags = flags


def parse_help(text, path):
    sections = {}
    header = None
    for line in text.splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():
            header = line[:-1] if line.endswith(":") else None
            continue
        if header is not None:
            sections.setdefault(header, []).append(line)

    subcommands = set()
    for name in ("Available Commands", "Additional Commands"):
        for line in sections.get(name, []):
            subcommands.add(line.split()[0])

    usages = [line.split() for line in sections.get("Usage", [])]
    command_usages = [tokens for tokens in usages if tokens[: len(path)] == list(path)]
    if not command_usages:
        sys.exit(f"error: could not read help for {' '.join(path)}: missing matching Usage line")
    takes_args = any(
        token not in USAGE_FILLERS
        for tokens in command_usages
        for token in tokens[len(path):]
    )

    flags = {}
    for name in ("Flags", "Global Flags", "Additional Flags"):
        for line in sections.get(name, []):
            spec = re.split(r"\s{2,}", line.strip(), maxsplit=1)[0]
            parts = spec.split()
            idx = next((i for i, p in enumerate(parts) if p.startswith("--")), None)
            if idx is not None:
                flags[parts[idx][2:]] = idx + 1 < len(parts)

    return Node(subcommands, takes_args, flags)


class Cli:
    def __init__(self, binary):
        self.binary = binary
        self._nodes = {}
        self._env = {**os.environ, "AKKA_DISABLE_PROMPTS": "true"}

    def run(self, args):
        result = subprocess.run(
            [self.binary, *args],
            capture_output=True,
            stdin=subprocess.DEVNULL,
            timeout=120,
            env=self._env,
        )
        if result.returncode:
            detail = (result.stderr or result.stdout).decode("utf-8", "replace").strip()
            sys.exit(f"error: akka {' '.join(args)} exited {result.returncode}: {detail}")
        return result.stdout.decode("utf-8", "replace")

    def version(self):
        lines = [l.strip() for l in self.run(["version"]).splitlines() if l.strip()]
        return lines[-1] if lines else ""

    def node(self, path):
        if path not in self._nodes:
            self._nodes[path] = parse_help(self.run([*path[1:], "--help"]), path)
        return self._nodes[path]


def check_mention(cli, tokens):
    """Walk one command line. Returns (problems, placeholder).

    problems is a list of (item, message). placeholder is True when a word
    where a subcommand is expected is not a lowercase name, so the line
    cannot be resolved and is skipped.
    """
    path = ("akka",)
    node = cli.node(path)
    i = 1
    while node.subcommands and i < len(tokens):
        token = tokens[i]
        if token.startswith("-"):
            m = LONG_FLAG.match(token) if token.startswith("--") else None
            if m and node.flags.get(m.group(1)) and m.group(2) is None:
                i += 1
            i += 1
            continue
        if token in node.subcommands:
            path = path + (token,)
            node = cli.node(path)
            i += 1
            continue
        if node.takes_args:
            break
        if not SUBCOMMAND_WORD.match(token):
            return [], True
        return [(" ".join(path + (token,)), "no such command")], False

    problems = []
    j = 1
    while j < len(tokens):
        token = tokens[j]
        j += 1
        if not token.startswith("--"):
            continue
        m = LONG_FLAG.match(token)
        if not m:
            continue
        name = m.group(1)
        if name not in node.flags:
            problems.append((" ".join(path) + " --" + name, "no such flag"))
        elif node.flags[name] and m.group(2) is None:
            j += 1
    return problems, False


def split_command(text, start):
    segment = text[start:]
    segment = SEGMENT_END.split(segment, maxsplit=1)[0]
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def code_regions(lines):
    """Yield (line_no, text, is_code) for the pieces of a Markdown file.

    Fenced blocks are yielded whole, with backslash continuations joined, as
    code. Prose between fences is joined and split on its inline code spans,
    which may run across line breaks; each span is yielded as code and the
    remaining prose, with the spans blanked out, as prose.
    """
    in_fence = False
    buffer_no, buffer = None, ""
    prose_no, prose = None, []

    def flush_prose():
        nonlocal prose_no, prose
        if prose_no is None:
            return
        text = "\n".join(prose)
        for m in CODE_SPAN.finditer(text):
            yield prose_no + text.count("\n", 0, m.start()), m.group(1), True
        yield prose_no, CODE_SPAN.sub(" ", text), False
        prose_no, prose = None, []

    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            yield from flush_prose()
            if buffer_no is not None:
                yield buffer_no, buffer, True
                buffer_no, buffer = None, ""
            in_fence = not in_fence
            continue
        if in_fence:
            if buffer_no is None:
                buffer_no = number
            stripped = line.rstrip()
            if stripped.endswith("\\"):
                buffer += stripped[:-1] + " "
            else:
                yield buffer_no, buffer + line, True
                buffer_no, buffer = None, ""
            continue
        if prose_no is None:
            prose_no = number
        prose.append(line)
    yield from flush_prose()
    if buffer_no is not None:
        yield buffer_no, buffer, True


def release_asset(version):
    system = {"Linux": "linux", "Darwin": "darwin", "Windows": "windows"}.get(platform.system())
    arch = {
        "x86_64": "amd64",
        "AMD64": "amd64",
        "amd64": "amd64",
        "arm64": "arm64",
        "aarch64": "arm64",
        "ARM64": "arm64",
    }.get(platform.machine())
    if system is None or arch is None:
        sys.exit(f"error: no released akka CLI for {platform.system()} {platform.machine()}; pass --cli PATH")
    stem = f"akka_{system}_{arch}_{version}"
    if system == "windows":
        return stem + ".zip", "akka.exe"
    return stem + ".tar.gz", "akka"


def download(url):
    try:
        with urllib.request.urlopen(url, timeout=120) as response:
            return response.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            sys.exit(f"error: {url} does not exist; the CLI version in plugins/akka/cli-version is not released")
        sys.exit(f"error: downloading {url} failed with HTTP {e.code}")


def fetch_cli(version, dest_dir):
    archive, binary_name = release_asset(version)
    base = f"{DOWNLOADS}/{version}"
    data = download(f"{base}/{archive}")

    expected = None
    for line in download(f"{base}/akka_checksums.txt").decode("utf-8").splitlines():
        fields = line.split()
        if len(fields) == 2 and fields[1].lstrip("*") == archive:
            expected = fields[0]
    if expected is None:
        sys.exit(f"error: {archive} is not listed in akka_checksums.txt for {version}")
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        sys.exit(f"error: checksum mismatch for {archive}: expected {expected}, got {actual}")

    if archive.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            content = zf.read(binary_name)
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            member = next(m for m in tf.getmembers() if m.isfile() and os.path.basename(m.name) == binary_name)
            content = tf.extractfile(member).read()

    path = os.path.join(dest_dir, binary_name)
    with open(path, "wb") as f:
        f.write(content)
    os.chmod(path, 0o755)
    return path


def load_ignores(path):
    entries = set()
    if not os.path.exists(path):
        return entries
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            file_part, _, item = line.partition(" ")
            entries.add((file_part, item.strip()))
    return entries


def main():
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Check plugin text against a released akka CLI.")
    parser.add_argument("version", nargs="?", help="released CLI version (default: plugins/akka/cli-version)")
    parser.add_argument("--cli", help="akka binary to check against instead of downloading one")
    parser.add_argument("--root", default=default_root, help="repository root to check (default: this repository)")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    plugins_dir = os.path.join(root, "plugins")
    version_file = os.path.join(plugins_dir, "akka", "cli-version")
    ignore_file = os.path.join(root, "bin", "cli-compat-ignore.txt")

    version = args.version
    if version is None:
        with open(version_file, encoding="utf-8") as f:
            version = f.read().strip()

    tmp = tempfile.mkdtemp(prefix="akka-cli-")
    try:
        binary = args.cli or fetch_cli(version, tmp)
        cli = Cli(binary)
        reported = cli.version()
        if reported != version:
            sys.exit(f"error: {binary} reports akka {reported!r}, expected {version}")

        root_subcommands = cli.node(("akka",)).subcommands
        if not root_subcommands:
            sys.exit("error: could not read help for akka: no subcommands listed")
        ignores = load_ignores(ignore_file)
        used_ignores = set()
        errors = []
        checked = placeholders = prose_skipped = 0
        prose_locations = []

        for dirpath, _, filenames in os.walk(plugins_dir):
            for name in sorted(filenames):
                if not name.endswith(".md"):
                    continue
                path = os.path.join(dirpath, name)
                relpath = os.path.relpath(path, root).replace(os.sep, "/")
                with open(path, encoding="utf-8") as f:
                    lines = f.read().splitlines()

                for line_no, text, is_code in code_regions(lines):
                    if not is_code:
                        for m in PROSE_MENTION.finditer(text):
                            if m.group(1) in root_subcommands:
                                prose_skipped += 1
                                at = line_no + text.count("\n", 0, m.start())
                                prose_locations.append(f"{relpath}:{at}")
                        continue
                    for m in MENTION_START.finditer(text):
                        tokens = split_command(text, m.start())
                        if len(tokens) < 2 or tokens[1] not in root_subcommands:
                            continue
                        problems, placeholder = check_mention(cli, tokens)
                        if placeholder:
                            placeholders += 1
                            continue
                        checked += 1
                        for item, message in problems:
                            if (relpath, item) in ignores:
                                used_ignores.add((relpath, item))
                                continue
                            errors.append((relpath, line_no, item, message))

        stale = sorted(ignores - used_ignores)
        for relpath, line_no, item, message in sorted(set(errors)):
            print(f"{relpath}:{line_no}: {item}: {message} in akka {version}")
        for relpath, item in stale:
            print(f"{os.path.relpath(ignore_file, root).replace(os.sep, '/')}: {relpath} {item}: ignore entry matched nothing")
        if prose_locations:
            print(f"not checked, outside code spans ({len(prose_locations)}):")
            for location in prose_locations:
                print(f"  {location}")

        print(
            f"checked {checked} command lines against akka {version}: "
            f"{len(set(errors))} problem(s), {len(used_ignores)} ignored, "
            f"{placeholders} skipped for placeholders, {prose_skipped} outside code spans not checked"
        )
        if not checked:
            print("error: no CLI command lines were checked", file=sys.stderr)
            return 1
        return 1 if errors or stale else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
