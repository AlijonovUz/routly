"""Command-line interface entry point for Routly."""

import argparse
from typing import List, Optional

from routly import __version__
from routly.cli.commands import (
    cmd_create,
    cmd_routes,
    cmd_runserver,
    cmd_secretkey,
    cmd_shell,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="routly", description="Routly Web & REST API microframework CLI."
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"Routly {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    create_parser = subparsers.add_parser(
        "create",
        help="Create a new Routly project (pass '.' for current directory)",
    )
    create_parser.add_argument(
        "project_name",
        nargs="?",
        default=".",
        help="Project folder name, or '.' for current directory (default: '.')",
    )

    runserver_parser = subparsers.add_parser(
        "runserver",
        help="Start the Routly WSGI development server",
    )
    runserver_parser.add_argument(
        "target",
        nargs="?",
        default="main:app",
        help="WSGI application in 'module:attr' format (default: main:app)",
    )
    runserver_parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host address (default: 127.0.0.1)",
    )
    runserver_parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Bind TCP port (default: 8000)",
    )
    runserver_parser.add_argument(
        "--reload",
        action="store_true",
        help="Automatically reload server when files change",
    )

    routes_parser = subparsers.add_parser(
        "routes",
        help="Display all registered URL routes",
    )
    routes_parser.add_argument(
        "target",
        nargs="?",
        default="main:app",
        help="WSGI application in 'module:attr' format (default: main:app)",
    )

    subparsers.add_parser(
        "secretkey",
        help="Generate a cryptographically secure SECRET_KEY",
    )

    shell_parser = subparsers.add_parser(
        "shell",
        help="Open an interactive Python shell with the app loaded",
    )
    shell_parser.add_argument(
        "target",
        nargs="?",
        default="main:app",
        help="WSGI application in 'module:attr' format (default: main:app)",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "create":
        return cmd_create(args.project_name)
    if args.command == "runserver":
        return cmd_runserver(
            args.target,
            host=args.host,
            port=args.port,
            reload=args.reload,
        )
    if args.command == "routes":
        return cmd_routes(args.target)
    if args.command == "secretkey":
        return cmd_secretkey()
    if args.command == "shell":
        return cmd_shell(args.target)

    parser.print_help()
    return 0
