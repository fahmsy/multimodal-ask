"""Two backends behind one signature: ask(image, question, ...) -> str.

Both send the image and the question in a *single* request and let the model reason
over them jointly. The point of this file is to make the two request shapes sit side
by side so the difference (and the shared idea) is obvious.
"""

from __future__ import annotations

import base64
import mimetypes


def _is_url(image: str) -> bool:
    return image.startswith(("http://", "https://"))


def _read_base64(path: str) -> tuple[str, str]:
    """Return (media_type, base64_data) for a local image file."""
    media_type = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return media_type, data


def ask_claude(
    image: str,
    question: str,
    model: str = "claude-opus-4-8",
    max_tokens: int = 2048,
) -> str:
    """Anthropic backend. Image + text in one user turn; reasoned over jointly."""
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    if _is_url(image):
        image_block = {"type": "image", "source": {"type": "url", "url": image}}
    else:
        media_type, data = _read_base64(image)
        image_block = {
            "type": "image",
            "source": {"type": "base64", "media_type": media_type, "data": data},
        }

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[
            {
                "role": "user",
                "content": [image_block, {"type": "text", "text": question}],
            }
        ],
    )
    # content is a list of blocks; collect the text ones.
    return "".join(b.text for b in response.content if b.type == "text")


def ask_openai(
    image: str,
    question: str,
    model: str = "gpt-4o",
    max_tokens: int = 2048,
) -> str:
    """OpenAI backend. Same idea, different surface: an image_url block (base64 as a data URI)."""
    from openai import OpenAI

    client = OpenAI()  # reads OPENAI_API_KEY from the environment

    if _is_url(image):
        url = image
    else:
        media_type, data = _read_base64(image)
        url = f"data:{media_type};base64,{data}"

    response = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {"type": "image_url", "image_url": {"url": url}},
                ],
            }
        ],
    )
    return response.choices[0].message.content or ""


PROVIDERS = {
    "claude": {"fn": ask_claude, "default_model": "claude-opus-4-8"},
    "openai": {"fn": ask_openai, "default_model": "gpt-4o"},
}
