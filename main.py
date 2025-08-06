#!/usr/bin/env python3
"""Entry point for the D&D Dungeon Master Assistant."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dm_assistant.core.cli_interface import CLIInterface


def main():
    """Main entry point for the DM Assistant."""
    cli = CLIInterface()
    cli.start_session()


if __name__ == "__main__":
    main()