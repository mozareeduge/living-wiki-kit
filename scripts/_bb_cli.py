"""Shared stamp flags for the black-box CLIs (OM-888: every write says who made it)."""
from __future__ import annotations
import argparse


def add_stamp(p: argparse.ArgumentParser, required: bool = True) -> None:
    g = p.add_argument_group("stamp (who made this change; unknown is allowed, blank is not)")
    for name in ("model", "provider", "effort", "host", "harness"):
        g.add_argument(f"--{name}", required=required)
    g.add_argument("--skill")
    g.add_argument("--session-ref")


def stamp(a: argparse.Namespace) -> dict:
    return {k: getattr(a, k) for k in ("model", "provider", "effort", "host", "harness", "skill", "session_ref")}
