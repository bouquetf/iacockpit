import argparse
import json
from pathlib import Path
import sqlite3
import sys
from threading import Event

from .registry import Registry
from .service import reconcile, report, scan, watch
from .source import Config


def main():
    parser = argparse.ArgumentParser(description="Monitor local Git revisions with Jenkins")
    parser.add_argument("--config", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("watch", "scan", "stop", "status", "measure"):
        commands.add_parser(name)
    commands.add_parser("retry").add_argument("attempt")
    commands.add_parser("dashboard").add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    if args.command == "measure":
        from .measure import measure
        return measure()
    if not args.config:
        parser.error("--config is required")
    registry = Registry(Config.read(args.config, offline=args.command in ("status", "stop", "dashboard")))
    match args.command:
        case "dashboard":
            from .dashboard import serve
            serve(registry, args.port)
        case "watch":
            with registry.exclusive():
                watch(registry, Event())
        case "stop":
            registry.stop()
        case "status":
            code = reconcile(registry)
            for row in registry.history():
                print(json.dumps(dict(row)))
            return code
        case "scan":
            return scan(registry)
        case "retry":
            if reconcile(registry):
                return 1
            attempt = registry.retry(args.attempt)
            if attempt is None:
                print("Retry cancelled before reservation by stop. No child attempt created.", file=sys.stderr)
                return 1
            return report(attempt)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (ValueError, KeyError, TypeError, AttributeError, OSError, sqlite3.Error, OverflowError):
        sys.exit("Check configuration, repository, authorization, registry and observer lock.")
