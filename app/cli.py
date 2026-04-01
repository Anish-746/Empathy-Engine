from __future__ import annotations

import argparse
import json

from app.service import EmpathyEngineService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Empathy Engine CLI")
    parser.add_argument("--text", required=True, help="Input text to synthesize")
    parser.add_argument(
        "--emotion-override",
        choices=["happy", "neutral", "frustrated"],
        default=None,
        help="Optional manual emotion override for demos",
    )
    parser.add_argument(
        "--output-format",
        choices=["wav", "mp3"],
        default="wav",
        help="Audio output format",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    service = EmpathyEngineService()
    result = service.synthesize(
        text=args.text,
        emotion_override=args.emotion_override,
        output_format=args.output_format,
    )
    print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    main()
