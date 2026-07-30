#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gift voucher / coupon generator — renders a premium voucher card to PNG (share)
and a single-page PDF (clickable link), with an embedded, scannable QR code.

Pure-Python + headless Chrome. No paid API. Every visible string is configurable.

Usage:
  python voucher.py --link "https://example.com/redeem?ref=abc" \
      --title "2 Months Free" --subtitle "Premium plan, on us" \
      --highlight "$0 for 2 months" --was "$99/mo" --note "worth $198" \
      --from-line "Acme Studio" --cta "Redeem now" \
      --badges "12,000+ users;4.9 rating;#1 in category" \
      --out ./out/voucher
"""
from __future__ import annotations
import argparse, base64, io, html, shutil, subprocess, sys
from pathlib import Path

try:
    import segno
except ImportError:
    sys.exit("segno가 필요합니다:  pip install segno pillow")


def find_chrome() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"), shutil.which("chromium"),
        shutil.which("chrome"), shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def qr_datauri(url: str, dark: str) -> str:
    """QR as base64 PNG data URI. border=4 quiet zone → reliably scannable."""
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="png", scale=16, border=4, dark=dark, light="#ffffff")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def build_html(o) -> str:
    e = html.escape
    qr = qr_datauri(o.link, o.header_bg)
    badges = "".join(
        f'<span class="b">{e(b.strip())}</span>' for b in o.badges.split(";") if b.strip()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
  * {{ margin:0; padding:0; box-sizing:border-box; -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
  html,body {{ font-family:"Apple SD Gothic Neo","Pretendard","Segoe UI",sans-serif; word-break:keep-all; }}
  @page {{ size: 920px 1100px; margin: 0; }}
  @media print {{ body {{ background:#fff; padding:24px; }} }}
  body {{ background:{o.page_bg}; padding:30px; display:flex; justify-content:center; align-items:flex-start; }}
  .card {{ width:860px; background:{o.body_bg}; border-radius:28px;
           box-shadow:0 12px 32px rgba(11,27,59,.20); overflow:hidden; }}
  .band {{ background:linear-gradient(135deg,{o.header_bg},{o.header_bg2}); color:#fff; padding:44px 56px 40px; }}
  .brand {{ display:flex; align-items:center; gap:10px; font-size:19px; letter-spacing:.22em; font-weight:700; color:#cdd8ee; }}
  .brand .dot {{ width:9px; height:9px; border-radius:50%; background:{o.accent}; }}
  .eyebrow {{ margin-top:26px; display:inline-block; font-size:16px; letter-spacing:.34em; font-weight:700; color:{o.accent}; }}
  .hero {{ margin-top:12px; font-size:72px; font-weight:800; line-height:1.06; letter-spacing:-.02em; }}
  .hero small {{ display:block; font-size:28px; font-weight:600; color:#aebbd6; margin-top:14px; letter-spacing:0; }}
  .value {{ margin-top:26px; display:inline-flex; align-items:baseline; gap:14px;
            background:rgba(199,162,75,.14); border:1px solid rgba(199,162,75,.5); padding:12px 22px; border-radius:999px; }}
  .value .now {{ font-size:26px; font-weight:800; color:#F2E4C4; }}
  .value .was {{ font-size:18px; color:#8fa0c2; text-decoration:line-through; }}
  .value .amt {{ font-size:16px; color:#aebbd6; }}
  .body {{ padding:40px 56px 30px; }}
  .from {{ font-size:21px; color:#3a4763; line-height:1.5; }}
  .from b {{ color:{o.header_bg}; }}
  .benefit {{ margin-top:6px; font-size:17px; color:#7a8399; }}
  .perf {{ position:relative; margin:30px -56px; border-top:2px dashed #d9d0bf; }}
  .perf::before,.perf::after {{ content:""; position:absolute; top:-24px; width:48px; height:48px; border-radius:50%; background:{o.page_bg}; }}
  .perf::before {{ left:-24px; }} .perf::after {{ right:-24px; }}
  .action {{ display:flex; gap:34px; align-items:center; padding:4px 0 8px; }}
  .qr {{ width:210px; height:210px; flex:none; background:#fff; padding:12px; border-radius:16px; box-shadow:0 6px 18px rgba(11,27,59,.12); }}
  .qr img {{ width:100%; height:100%; display:block; image-rendering:pixelated; }}
  .act-r {{ flex:1; }}
  .cta {{ display:block; text-align:center; text-decoration:none; background:linear-gradient(135deg,{o.accent2},{o.header_bg});
          color:#fff; font-size:26px; font-weight:800; padding:24px; border-radius:16px; box-shadow:0 12px 26px rgba(26,115,232,.28); }}
  .cta small {{ display:block; font-size:14px; font-weight:600; color:#bcd2f5; margin-top:6px; word-break:break-all; }}
  .qr-cap {{ margin-top:12px; text-align:center; font-size:15px; color:#8a93a8; }}
  .trust {{ margin-top:26px; display:flex; justify-content:center; gap:12px; flex-wrap:wrap; }}
  .trust .b {{ font-size:14px; color:#556; background:#efe9dc; padding:8px 14px; border-radius:999px; }}
  .fine {{ margin-top:22px; font-size:13px; line-height:1.7; color:#9aa0ab; text-align:center; }}
</style></head><body>
  <div class="card">
    <div class="band">
      <div class="brand"><span class="dot"></span>{e(o.brand)}</div>
      <span class="eyebrow">{e(o.eyebrow)}</span>
      <div class="hero">{e(o.title)}<small>{e(o.subtitle)}</small></div>
      {'<div class="value"><span class="now">'+e(o.highlight)+'</span>'+('<span class="was">'+e(o.was)+'</span>' if o.was else '')+('<span class="amt">'+e(o.note)+'</span>' if o.note else '')+'</div>' if o.highlight else ''}
    </div>
    <div class="body">
      <div class="from"><b>{e(o.from_line)}</b></div>
      <div class="benefit">{e(o.benefit)}</div>
      <div class="perf"></div>
      <div class="action">
        <div class="qr"><img src="{qr}" alt="QR"></div>
        <div class="act-r">
          <a class="cta" href="{e(o.link)}">{e(o.cta)} →<small>{e(o.link)}</small></a>
          <div class="qr-cap">← scan the QR with your phone</div>
        </div>
      </div>
      {'<div class="trust">'+badges+'</div>' if badges else ''}
      {'<div class="fine">'+e(o.fine)+'</div>' if o.fine else ''}
    </div>
  </div>
</body></html>"""


def render(o):
    chrome = o.chrome or find_chrome()
    if not chrome:
        sys.exit("Chrome/Chromium을 못 찾았습니다. --chrome 로 경로를 지정하세요.")
    out = Path(o.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    html_path = out.with_suffix(".html")
    png_path = out.with_suffix(".png")
    pdf_path = out.with_suffix(".pdf")
    html_path.write_text(build_html(o), encoding="utf-8")
    base = [chrome, "--headless", "--disable-gpu"]
    subprocess.run(base + ["--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                   capture_output=True, timeout=60)
    subprocess.run(base + ["--force-device-scale-factor=2", "--window-size=940,1300",
                            f"--screenshot={png_path}", html_path.as_uri()],
                   capture_output=True, timeout=60)
    _autocrop(png_path)
    _verify_qr(png_path, o.link)
    print(f"PNG: {png_path}\nPDF: {pdf_path}")


def _autocrop(png_path, margin=20):
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return
    im = Image.open(png_path).convert("RGB")
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    bbox = ImageChops.difference(im, bg).getbbox()
    if bbox:
        l, t, r, b = bbox
        im.crop((max(0, l - margin), max(0, t - margin),
                 min(im.width, r + margin), min(im.height, b + margin))).save(png_path)


def _verify_qr(png_path, link):
    try:
        import cv2  # optional
        data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(png_path)))
        print("QR:", "OK ✓" if data == link else f"MISMATCH ({data!r})")
    except Exception:
        pass  # cv2 optional; QR is still valid


def main():
    ap = argparse.ArgumentParser(description="Gift voucher / coupon generator (PNG + PDF + QR).")
    ap.add_argument("--link", required=True, help="Redeem URL (embedded in QR + clickable in PDF)")
    ap.add_argument("--title", default="2 Months Free")
    ap.add_argument("--subtitle", default="Premium plan, on us")
    ap.add_argument("--highlight", default="$0 for 2 months")
    ap.add_argument("--was", default="$99/mo")
    ap.add_argument("--note", default="worth $198")
    ap.add_argument("--from-line", dest="from_line", default="A little gift to celebrate 🎁")
    ap.add_argument("--benefit", default="Redeem in one click — nothing to set up.")
    ap.add_argument("--cta", default="Redeem now")
    ap.add_argument("--brand", default="YOUR BRAND")
    ap.add_argument("--eyebrow", default="G I F T   V O U C H E R")
    ap.add_argument("--badges", default="12,000+ users;4.9 rating;#1 in category",
                    help="세미콜론(;)으로 구분")
    ap.add_argument("--fine", default="")
    ap.add_argument("--out", default="./out/voucher", help="출력 경로(확장자 제외)")
    ap.add_argument("--chrome", default="", help="Chrome/Chromium 실행 경로(자동탐지 실패 시)")
    # 색 테마
    ap.add_argument("--header-bg", dest="header_bg", default="#0B1B3B")
    ap.add_argument("--header-bg2", dest="header_bg2", default="#16305f")
    ap.add_argument("--body-bg", dest="body_bg", default="#F8F5EF")
    ap.add_argument("--page-bg", dest="page_bg", default="#eceff3")
    ap.add_argument("--accent", default="#C7A24B")
    ap.add_argument("--accent2", default="#1a73e8")
    render(ap.parse_args())


if __name__ == "__main__":
    main()
