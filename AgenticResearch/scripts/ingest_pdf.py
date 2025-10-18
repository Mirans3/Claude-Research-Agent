#!/usr/bin/env python3
"""
Ingest a PDF into a dated research brief and extract figures.
Requires: pip install pymupdf
"""
import sys, datetime, pathlib, re
import fitz  # PyMuPDF

MIN_W = 280   # pixels threshold to skip icons/logos
MIN_H = 180
CAPTION_NEAR_PT = 120  # search radius in points around image bbox

def safe_name(s: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in s)[:80]

def extract_text_and_images(pdf_path: pathlib.Path, media_dir: pathlib.Path):
    doc = fitz.open(pdf_path)
    media_dir.mkdir(parents=True, exist_ok=True)
    text_pages = []
    figure_entries = []  # (page, rel_path, width, height, caption)
    img_counter = 0

    for pno in range(len(doc)):
        page = doc[pno]
        # text
        text_pages.append(page.get_text("text"))

        # raw dict to find image blocks with bbox
        raw = page.get_text("rawdict")
        text_blocks = [b for b in raw["blocks"] if b["type"] == 0]
        img_blocks = [b for b in raw["blocks"] if b["type"] == 1]

        for b in img_blocks:
            xref = b.get("image")
            bbox = b["bbox"]  # x0, y0, x1, y1 in points
            # export the image
            try:
                pix = fitz.Pixmap(doc, xref)
            except Exception:
                # fallback via doc.extract_image if available
                info = doc.extract_image(xref)
                data = info["image"]
                ext = info["ext"]
                out = media_dir / f"fig_{pno+1:02d}_{img_counter+1:03d}.{ext}"
                out.write_bytes(data)
                width = info.get("width", 0)
                height = info.get("height", 0)
            else:
                # Ensure RGB
                if pix.alpha:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                width, height = pix.width, pix.height
                ext = "png"
                out = media_dir / f"fig_{pno+1:02d}_{img_counter+1:03d}.{ext}"
                pix.save(out.as_posix())

            if width < MIN_W or height < MIN_H:
                continue  # skip tiny images like icons

            # try to find a nearby caption (text block close to bbox)
            cap = ""
            bx0, by0, bx1, by1 = bbox
            def block_center(tb):
                x0, y0, x1, y1 = tb["bbox"]
                return (x0+x1)/2.0, (y0+y1)/2.0
            def near(tb):
                x0, y0, x1, y1 = tb["bbox"]
                # simple Manhattan distance within radius
                cx, cy = block_center(tb)
                cx_img, cy_img = (bx0+bx1)/2.0, (by0+by1)/2.0
                return abs(cx - cx_img) <= CAPTION_NEAR_PT and abs(cy - cy_img) <= CAPTION_NEAR_PT

            # prefer blocks that look like captions: contain 'Fig' or 'Figure'
            caption_candidates = []
            for tb in text_blocks:
                if not near(tb):
                    continue
                text = "".join([sp["text"] for line in tb["lines"] for sp in line["spans"]]).strip()
                if not text:
                    continue
                score = 0
                if re.search(r"\b(fig(?:ure)?\.?|Exhibit)\b", text, re.I):
                    score += 5
                # distance score
                cx, cy = block_center(tb)
                cx_img, cy_img = (bx0+bx1)/2.0, (by0+by1)/2.0
                dist = abs(cx - cx_img) + abs(cy - cy_img)
                score += max(0, int(10 - dist/20))
                caption_candidates.append((score, text))

            if caption_candidates:
                caption_candidates.sort(reverse=True, key=lambda t: t[0])
                cap = caption_candidates[0][1]
            else:
                cap = "No caption found, see surrounding paragraph."

            rel_path = out.relative_to(media_dir.parent)
            figure_entries.append((pno+1, str(rel_path), width, height, cap))
            img_counter += 1

    full_text = "\n\n".join(t.strip() for t in text_pages if t)
    return full_text, figure_entries

def build_brief_md(template_md: str, title: str, source_text: str, figures, media_dir: pathlib.Path):
    # Insert title and source text
    body = template_md.replace("## SOURCE MATERIAL", f"# {title}\n\n## SOURCE MATERIAL")
    body = body.rstrip() + "\n\n" + source_text.strip() + "\n\n"
    if figures:
        body += "\n---\n\n## FIGURE INDEX (images saved alongside this brief)\n"
        for page, rel, w, h, cap in figures:
            body += f"- [p{page}] `{rel}` ({w}×{h}) — {cap}\n"
        body += "\n"
    return body

def main():
    if len(sys.argv) < 2:
        print("Usage: ingest_pdf.py path/to/file.pdf [Custom Title]")
        sys.exit(1)
    pdf_path = pathlib.Path(sys.argv[1]).expanduser().resolve()
    title = sys.argv[2] if len(sys.argv) > 2 else pdf_path.stem

    repo_root = pathlib.Path(__file__).resolve().parents[1]
    template = (repo_root / "prompts" / "Claude_Research_Summarizer.md").read_text(encoding="utf-8")

    media_dir = pdf_path.parent / f"{pdf_path.stem}_media"
    text, figures = extract_text_and_images(pdf_path, media_dir)

    date = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    out_name = f"{date}__{safe_name(title)}.md"
    out_path = repo_root / "research" / out_name
    out_path.write_text(build_brief_md(template, title, text, figures, media_dir), encoding="utf-8")

    print("Created brief:", out_path)
    print("Extracted images:", media_dir)

if __name__ == "__main__":
    main()
