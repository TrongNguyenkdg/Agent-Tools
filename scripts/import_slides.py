# /// script
# requires-python = ">=3.12"
# dependencies = ["pymupdf==2.3", "rapidocr==3.10.1", "onnxruntime==1.32.0", "numpy==2.6.0"]
# ///
"""Convert the local DAI6 slides to searchable Markdown with stable slide numbers."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pymupdf
from rapidocr import RapidOCR

# The export timestamps are temporary. Keep the citation IDs stable across downloads.
DECKS = {
    "agents-intro": "01-intro",
    "agents-week-1": "02-week-1-foundations",
    "agents-week-2": "03-week-2-mcp-rag",
    "agents-week-3": "04-week-3-multi-agent-agentops",
    "agents-week-3-extra": "04-week-3-addnl",
    "agents-project": "05-project",
    "llms-1": "DAI6 - LLMs 1. Intro",
    "llms-2": "DAI6 - LLMs 2 Prompt Engineering",
    "llms-3": "DAI6 - LLMs 3 Fine-tuning - RAG - APIs",
    "llms-4": "DAI6 - LLMs 4 Use Cases",
    "llms-5": "DAI6 - LLMs 5 Multimodal LLMs",
    "llms-6": "DAI6 - LLMs 6 How to Become an AI Professional",
    "mlops": "DAI6 - MLOps",
    "recommender-systems": "Recommender Systems",
}
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "lectures"


def odp_text(path: Path) -> list[str]:
    """Read visible paragraphs in slide order. Speaker notes are separate from the slide."""
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
    slides = []
    for page in root.findall(".//{*}presentation/{*}page"):
        paragraphs = []
        for shape in page:
            if shape.tag.endswith("}notes"):
                continue
            for paragraph in shape.findall(".//{*}p"):
                # ODP represents some spaces as XML elements between styled words.
                for space in paragraph.findall(".//{*}s"):
                    space.text = " "
                paragraphs.append("".join(paragraph.itertext()).strip())
        slides.append("\n".join(line for line in paragraphs if line))
    return slides


def ocr_text(result) -> str:
    """Keep the MLOps comparison columns together when OCR reads across rows."""
    lines = list(result.txts or ())
    # Only this layout has been checked against the original. Other slides keep
    # their existing reading order, including diagrams and full-width captions.
    if "MLOps vs DevOps" not in lines or "ML-Specific Challenges" not in lines:
        return "\n".join(lines)
    left = lines.index("Similarities")
    right = lines.index("ML-Specific Challenges")
    divider = (result.boxes[left][0][0] + result.boxes[right][0][0]) / 2
    # The headings identify the columns. Keep the summary below both lists.
    shared, specific, footer = [], [], []
    for line, box in zip(lines[right + 1:], result.boxes[right + 1:], strict=True):
        if line.startswith("• "):
            column = shared if box[0][0] < divider else specific
            column.append(line.removeprefix("• "))
        elif line.startswith("Code + Data + Model"):
            footer.append(line)
    # Fail visibly if a new export changes the layout instead of losing evidence.
    if not shared or not specific or not footer:
        raise ValueError("Check the MLOps vs DevOps slide layout before importing.")
    return "\n".join([*lines[:left], lines[left], *shared, lines[right], *specific, *footer])


def extract(page, editable: str, ocr: RapidOCR) -> tuple[str, str]:
    """Recover text from screenshots and diagrams that have no editable paragraphs."""
    # Keep the original text blocks together. Sorting by vertical position
    # interleaves the two columns on the Week 2 hybrid search slide.
    blocks = page.get_text("blocks")
    rendered = "\n".join(" ".join(block[4].split()) for block in blocks if block[6] == 0)
    text = editable if len(editable) > len(rendered) else rendered
    method = "odp" if text == editable else "pdf"
    # Large illustrations can contain entire explanations, even on titled slides.
    large_image = any(pymupdf.Rect(image["bbox"]).get_area() > page.rect.get_area() * 0.16
                      for image in page.get_image_info())
    if large_image or len(text) < 65:
        pix = page.get_pixmap(dpi=120)
        pixels = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
        result = ocr(pixels)
        recognized = ocr_text(result)
        if len(recognized) > len(text):
            text, method = recognized, "ocr"
    # Remove recurring lecture banners and page numbers from the evidence.
    lines = [" ".join(line.split()) for line in text.splitlines()]
    lines = [line for line in lines if line and not re.fullmatch(r"\d+(?:\s*/\s*\d+)?", line)
             and not line.startswith("KdG · DAI6") and not line.startswith("WEEK ")]
    # A literal Markdown heading inside the slide must stay part of its body.
    lines = [line.removeprefix("## ") for line in lines]
    return "\n".join(lines), method


def import_deck(folder: Path, key: str, ocr: RapidOCR) -> dict:
    """Write one Markdown document per lecture, preserving the original page numbers."""
    name = DECKS[key]
    # Select one export per lecture. The combined Agents PDF repeats the weekly decks.
    pdfs = sorted(folder.glob(f"{name}-*.pdf")) if not key.startswith("agents-") else [folder / f"{name}.pdf"]
    odps = sorted(folder.glob(f"{name}-*.odp"))
    if not pdfs or not pdfs[0].is_file():
        raise FileNotFoundError(f"Missing slide PDF for {name} in {folder}")
    editable = odp_text(odps[0]) if odps else []
    if any(odp_text(path) != editable for path in odps[1:]):
        raise ValueError(f"Conflicting ODP exports for {name}")
    with pymupdf.open(pdfs[0]) as doc:
        if editable and len(editable) != len(doc):
            raise ValueError(f"PDF and ODP have different slide counts for {name}")
        sections = [f"# {name}"]
        methods = {}
        for index, page in enumerate(doc):
            text, method = extract(page, editable[index] if editable else "", ocr)
            if text:
                sections.append(f"## Slide {index + 1}\n\n{text}")
                methods[str(index + 1)] = method
        # Replace a completed deck in one operation so readers never see a partial file.
        target = OUTPUT / f"{key}.md"
        temporary = target.with_suffix(".tmp")
        temporary.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
        temporary.replace(target)
        print(f"{key}: {len(methods)}/{len(doc)} slides, {list(methods.values()).count('ocr')} OCR", flush=True)
        return {"pdf": pdfs[0].name, "odp": odps[0].name if odps else None,
                "pages": len(doc), "methods": methods}


def main() -> None:
    # The PDF and OCR packages are large and only this script needs them. They are listed at
    # the top of this file, so the companion itself installs without them.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local folder containing the supplied DAI6 slides")
    parser.add_argument("--deck", choices=DECKS, action="append", help="Import only this deck. Repeat for more.")
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = OUTPUT / "sources.json"
    sources = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    ocr = RapidOCR()
    for key in args.deck or DECKS:
        sources[key] = import_deck(args.folder, key, ocr)
        manifest.write_text(json.dumps(sources, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
