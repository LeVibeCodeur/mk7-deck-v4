#!/usr/bin/env python3
"""Build a native Linux x86-64 preview. No Steam account or game required."""
import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build/MK7-Deck-V4")
    parser.add_argument("--archives", type=Path, help="directory with the two upstream ZIP archives")
    parser.add_argument("--sources", type=Path, help="use prepared source trees from a trusted source bundle")
    parser.add_argument("--test", action="store_true", help="also run the runtime library tests")
    args = parser.parse_args()
    if args.archives and args.sources:
        parser.error("Choose either --sources or --archives")
    if sys.platform != "linux" or platform.machine() != "x86_64":
        parser.error("Build on x86-64 Linux")
    if args.out.exists() or args.out.is_symlink():
        parser.error("The output folder must be new")
    needs = ["cargo", "rustc", "cc", "pkg-config"] + ([] if args.sources else ["git"])
    for tool in needs:
        if not shutil.which(tool):
            parser.error("Missing tool: " + tool)
    subprocess.run(["pkg-config", "--exists", "alsa", "libudev"], check=True)
    env = os.environ.copy()
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    env.update(CARGO_TARGET_DIR=str(build / "target"), CARGO_PROFILE_RELEASE_LTO="false",
               CARGO_PROFILE_RELEASE_CODEGEN_UNITS="12", CARGO_PROFILE_RELEASE_DEBUG="0",
               CARGO_PROFILE_RELEASE_STRIP="symbols")
    with tempfile.TemporaryDirectory(dir=build) as temp:
        sources = args.sources.resolve() if args.sources else Path(temp) / "src"
        if not args.sources:
            cmd = [sys.executable, "-I", "-B", ROOT / "tools/prepare.py", "--out", sources]
            if args.archives:
                cmd.extend(["--archives", args.archives.resolve()])
            subprocess.run(cmd, check=True)
        project = sources / "MK7Recomp-1.2.3"
        flags = ["--remap-path-prefix=" + str(Path.home()) + "=/home/builder",
                 "--remap-path-prefix=" + str(ROOT) + "=/build",
                 "--remap-path-prefix=" + str(sources) + "=/src"]
        current = env.get("CARGO_ENCODED_RUSTFLAGS")
        if current is None:
            current = "\x1f".join(env.get("RUSTFLAGS", "").split())
        env["CARGO_ENCODED_RUSTFLAGS"] = "\x1f".join(([current] if current else []) + flags)
        args_cargo = ["--locked", "--release", "-p", "zakuro"]
        subprocess.run(["cargo", "build", *args_cargo, "--bin", "mario-kart-7"],
                       env=env, cwd=project, check=True)
        if args.test:
            subprocess.run(["cargo", "test", *args_cargo, "--lib", "--", "--test-threads=1"],
                           env=env, cwd=project, check=True)
        launcher = Path(temp) / "Jouer"
        subprocess.run(["cc", "-std=c11", "-Os", "-s", "-Wall", "-Wextra",
                        ROOT / "launcher/launch.c", "-o", launcher], check=True)
        subprocess.run([sys.executable, "-I", "-B", ROOT / "package/pack.py",
                        launcher, build / "target/release/mario-kart-7", "--out", args.out.resolve()], check=True)
        print("Package:", args.out)


if __name__ == "__main__":
    main()
