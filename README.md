# 🎟️ Gift Voucher Generator

Generate a **premium gift-voucher / coupon** as a shareable **PNG** and a
single-page **PDF** (with a clickable link) — complete with a scannable **QR code**.

Pure Python + headless Chrome. **No paid image API.** Every visible string and
color is configurable from the command line.

![example voucher](examples/voucher.png)

## Why

Sending a raw referral URL looks like spam. A designed voucher reads as a
*gift* — higher trust, higher click-through. Handy for referral programs,
event coupons, store gift cards, partner perks, etc.

## Features

- 🖼️ **PNG** (for sharing on KakaoTalk / messengers / social) — tightly auto-cropped to the card
- 📄 **PDF** — single page, with a **clickable** redeem link
- 🔳 **QR code** with a proper quiet zone (reliably scannable), auto-verified if OpenCV is installed
- 🎨 Fully configurable text + color theme via CLI flags
- 🈳 Korean/CJK-safe line breaking (`word-break: keep-all`)
- 🚫 No external/paid services

## Install

```bash
pip install segno pillow
# optional — enables automatic QR self-verification:
pip install opencv-python-headless
```

You also need **Google Chrome** or **Chromium** installed (used headlessly to render).
On macOS the default install path is auto-detected; otherwise pass `--chrome /path/to/chrome`.

## Usage

```bash
python voucher.py \
  --link "https://example.com/redeem?ref=abc123" \
  --title "2 Months Free" \
  --subtitle "Premium plan, on us" \
  --highlight "$0 for 2 months" --was "$99/mo" --note "worth $198" \
  --from-line "A little gift to celebrate 🎁" \
  --cta "Redeem now" \
  --brand "YOUR BRAND" \
  --badges "12,000+ users;4.9 rating;#1 in category" \
  --out ./out/voucher
```

Produces `out/voucher.png` and `out/voucher.pdf`.

### Options

| Flag | Meaning |
|---|---|
| `--link` *(required)* | Redeem URL — embedded in the QR **and** the clickable PDF button |
| `--title` / `--subtitle` | Hero headline / sub |
| `--highlight` / `--was` / `--note` | Value chip (e.g. `$0 for 2 months` · ~~`$99/mo`~~ · `worth $198`) |
| `--from-line` / `--benefit` | Warm line + one-line benefit |
| `--cta` | Button label |
| `--brand` / `--eyebrow` | Small brand label / eyebrow |
| `--badges` | Trust badges, split by `;` |
| `--fine` | Fine print (optional) |
| `--out` | Output path without extension |
| `--chrome` | Chrome/Chromium path (if auto-detect fails) |
| `--header-bg` `--accent` `--body-bg` … | Color theme |

## How it works

1. Builds a self-contained HTML card (QR embedded as a base64 data-URI).
2. Renders it with headless Chrome twice — `--print-to-pdf` (keeps links clickable)
   and `--screenshot` (2× DPI).
3. Auto-crops the PNG to the card with Pillow, and verifies the QR decodes to the
   right URL (if OpenCV is present).

## License

MIT — see [LICENSE](LICENSE).
