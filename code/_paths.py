#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resolve evaluation inputs without hard-coding anyone's local filesystem.

No evaluation data ships with this repository (see MANIFEST.md), so every script
that needs data must be told where it is. Point the environment variables below
at your own copy, or pass the path on the command line.

    UNDERSEAL_EVAL50_GT   official eval_50 ground-truth .jsonl
    UNDERSEAL_EVAL50_IMG  directory of eval_50 page images

Failing loudly with instructions is deliberate: a default that silently points
at a path only one machine has is worse than no default at all.
"""
import os
import sys


def require_path(env_var, description, cli_value=None):
    """Return an existing path from cli_value, else from env_var, else exit(2)."""
    value = cli_value or os.environ.get(env_var, "")
    if not value:
        sys.exit(
            "error: %s not set.\n"
            "  Set the environment variable %s, or pass the path explicitly.\n"
            "  This repository ships no evaluation data; see MANIFEST.md.\n"
            % (description, env_var)
        )
    if not os.path.exists(value):
        sys.exit("error: %s does not exist: %s\n" % (description, value))
    return value
