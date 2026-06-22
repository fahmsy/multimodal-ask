# multimodal-ask

A tiny, provider-agnostic CLI for **"image + question → answer"**. Point it at an image
(local file or URL) and ask something; it sends both in a *single* API call and prints the
answer. Swap between **Claude** and **OpenAI** with one flag.

> Companion project for the blog post **["The Multimodal Turn"](https://github.com/fahmsy/learnai/blob/main/posts/2024-06-the-multimodal-turn.md)**.
> The post is about the mid-2024 moment when GPT-4o and Claude 3.5 Sonnet made native image
> understanding a default capability. This tool runs against *today's* models by default
> (`claude-opus-4-8`, `gpt-4o`) — point `--model` at an older one to reproduce the 2024 era.

## What it demonstrates

The thing worth internalizing isn't a vendor SDK — it's the **request shape**. A modern
multimodal model takes an image block and a text block in the *same* user turn and reasons
over them jointly. No OCR step, no caption hop. This repo shows that shape twice, behind
one interface, so you can see where vision is reliable and where it quietly guesses.

## Setup

```bash
pip install -r requirements.txt

# Set the key for whichever provider you'll use:
export ANTHROPIC_API_KEY="sk-ant-..."   # for --provider claude (default)
export OPENAI_API_KEY="sk-..."          # for --provider openai
```

## Usage

```bash
# Claude (default provider)
python -m multimodal_ask chart.png "Which line is trending down, and what's its label?"

# OpenAI
python -m multimodal_ask --provider openai chart.png "Summarize this dashboard."

# A URL works too
python -m multimodal_ask https://example.com/diagram.png "What does this diagram show?"

# Pin a specific model (e.g. to reproduce the 2024 era)
python -m multimodal_ask --provider claude --model claude-sonnet-4-6 photo.jpg "What's in this image?"
```

| Flag | Default | Notes |
| --- | --- | --- |
| `--provider` | `claude` | `claude` or `openai` |
| `--model` | provider's default | `claude-opus-4-8` / `gpt-4o` |
| `--max-tokens` | `2048` | answer length cap |

Supported image types: PNG, JPEG, GIF, WebP (local path or `http(s)://` URL).

## What I learned / trade-offs

- **One call, joint reasoning.** Both providers accept image + text in a single request and
  attend over them together — that's the whole shift the post is about. The SDK surfaces
  differ (Anthropic: a typed `image` content block with a `source`; OpenAI: an `image_url`
  block, with base64 passed as a `data:` URI), but the *idea* is identical.
- **Where it's reliable vs. where it guesses.** Ask the same model to *describe* a chart and
  it's excellent; ask it to *read exact values off a dense table* or *count* small repeated
  elements and reliability drops. Good rule from the post: use multimodal models for
  understanding/triage, keep a deterministic tool in the loop when you need exactness.
- **Abstraction earns its keep fast.** Hiding the two request shapes behind one `ask()`
  function made it trivial to run the same prompt through both and compare — which is exactly
  the experiment the blog post is making.

## Project layout

```
multimodal_ask/
  __main__.py    # entry point (python -m multimodal_ask)
  cli.py         # arg parsing, provider dispatch
  providers.py   # ask_claude() + ask_openai() behind a common signature
examples/        # sample inputs/outputs
```
