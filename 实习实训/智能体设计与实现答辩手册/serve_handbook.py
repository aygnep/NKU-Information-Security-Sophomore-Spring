#!/usr/bin/env python3
"""Serve the exported handbook and bridge Vinext's RSC request paths."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


class HandbookRequestHandler(SimpleHTTPRequestHandler):
    """Static-file handler with Vinext RSC path compatibility."""

    def _rewrite_rsc_path(self) -> None:
        parts = urlsplit(self.path)

        if parts.path == "/.rsc":
            rewritten_path = "/index.rsc"
        elif parts.path.endswith("/.rsc"):
            rewritten_path = f"{parts.path[:-len('/.rsc')]}.rsc"
        else:
            return

        self.path = urlunsplit(("", "", rewritten_path, parts.query, ""))

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        self._rewrite_rsc_path()
        super().do_GET()

    def do_HEAD(self) -> None:  # noqa: N802 - stdlib handler API
        self._rewrite_rsc_path()
        super().do_HEAD()


def parse_args() -> argparse.Namespace:
    handbook_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Serve the exported defense handbook")
    parser.add_argument("--host", default="127.0.0.1", help="Listening host")
    parser.add_argument("--port", type=int, default=4174, help="Listening port")
    parser.add_argument(
        "--directory",
        type=Path,
        default=handbook_dir / "dist" / "client",
        help="Static export directory",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    static_dir = args.directory.expanduser().resolve()
    entrypoint = static_dir / "index.html"
    rsc_entrypoint = static_dir / "index.rsc"

    if not entrypoint.is_file() or not rsc_entrypoint.is_file():
        raise SystemExit(
            "静态答辩手册不完整：请先运行 npm run build，"
            f"并确认 {entrypoint} 和 {rsc_entrypoint} 存在。"
        )

    handler = partial(HandbookRequestHandler, directory=str(static_dir))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"答辩手册已启动：http://{args.host}:{args.port}", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n答辩手册已停止。", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
