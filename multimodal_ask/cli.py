from __future__ import annotations

import argparse
import sys

from .providers import PROVIDERS


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="multimodal-ask",
        description="Send an image + question in one call and print the answer.",
    )
    parser.add_argument("image", help="Path to a local image, or an http(s) URL.")
    parser.add_argument("question", help="What to ask about the image.")
    parser.add_argument(
        "--provider",
        choices=sorted(PROVIDERS),
        default="claude",
        help="Which model provider to use (default: claude).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Override the provider's default model.",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=2048,
        help="Maximum answer length (default: 2048).",
    )
    args = parser.parse_args(argv)

    provider = PROVIDERS[args.provider]
    model = args.model or provider["default_model"]

    try:
        answer = provider["fn"](
            image=args.image,
            question=args.question,
            model=model,
            max_tokens=args.max_tokens,
        )
    except FileNotFoundError:
        print(f"error: image not found: {args.image}", file=sys.stderr)
        return 1
    except Exception as exc:  # surface the provider's error without a stack trace
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    print(answer)
    return 0
