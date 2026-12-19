from __future__ import annotations

import argparse
import os

import uvicorn

from localmed.paths import data_dir, repo_root


def main() -> None:
    parser = argparse.ArgumentParser(description="Núcleo local de Localmed")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("LOCALMED_PORT", "8765")))
    parser.add_argument("--mock-llm", action="store_true")
    parser.add_argument("--root", default=None)
    args = parser.parse_args()
    if args.root:
        os.environ["LOCALMED_ROOT"] = args.root
    if args.mock_llm:
        os.environ["LOCALMED_MOCK_LLM"] = "1"
    os.environ.setdefault("LOCALMED_ROOT", str(repo_root()))
    data_dir()
    uvicorn.run("localmed.api:app", host=args.host, port=args.port, reload=False, log_level="info")


if __name__ == "__main__":
    main()
