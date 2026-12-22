"""Convert an image file to a base64 data URL for use in HTML."""

import argparse
import base64
import io
from pathlib import Path

from PIL import Image


FORMATS = {
    "jpeg": ("JPEG", "image/jpeg"),
    "png": ("PNG", "image/png"),
    "webp": ("WEBP", "image/webp"),
}


def main():
    parser = argparse.ArgumentParser(
        description="Convert an image to a base64 data URL."
    )
    parser.add_argument("image", type=Path, help="Image file to convert")
    parser.add_argument(
        "--format",
        choices=FORMATS,
        default="jpeg",
        help="Output image format (default: jpeg)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=90,
        help="JPEG or WebP quality from 1 to 100 (default: 90)",
    )
    args = parser.parse_args()

    if not args.image.is_file():
        parser.error(f"image file not found: {args.image}")
    if not 1 <= args.quality <= 100:
        parser.error("--quality must be between 1 and 100")

    image_format, mime_type = FORMATS[args.format]
    with Image.open(args.image) as image:
        if args.format == "jpeg":
            image = image.convert("RGB")

        buffer = io.BytesIO()
        save_options = (
            {"quality": args.quality}
            if args.format in {"jpeg", "webp"}
            else {}
        )
        image.save(buffer, format=image_format, **save_options)

    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    print(f"data:{mime_type};base64,{encoded}")


if __name__ == "__main__":
    main()
