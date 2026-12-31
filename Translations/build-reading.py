"""Compatibility command for the translated editions. Defaults to Dutch."""
from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("language", nargs="?", choices=("nl", "fr", "de", "es"), default="nl")
    builder = run_path(str(Path(__file__).resolve().parents[1] / "reader/build.py"))
    builder["build"](parser.parse_args().language)
