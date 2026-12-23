"""
ray-space-h5-lite — Universal H5 Asset Intake Script (MIT License)
Author: RAYMOND王 <RAYMONDAIX@outlook.com>

Ingests ZIP archives, nested image folders, PPTX decks (images + slide text),
PDF files (embedded JPEGs), or single images, optimizes them for H5 delivery,
and emits assets_manifest.json (+ slides_text.json).
"""
import argparse
import io
import json
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from PIL import Image, ImageOps

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def _decode_zip_name(info: zipfile.ZipInfo) -> str:
    if info.flag_bits & 0x800:
        return info.filename
    try:
        return info.filename.encode("cp437").decode("gbk")
    except Exception:
        try:
            return info.filename.encode("cp437").decode("utf-8")
        except Exception:
            return info.filename


def _orientation(w: int, h: int) -> str:
    ratio = w / max(h, 1)
    if ratio >= 1.65:
        return "wide"
    if ratio >= 1.15:
        return "landscape"
    if ratio >= 0.85:
        return "square"
    return "portrait"


def _dominant_hex(im: Image.Image) -> str:
    try:
        small = im.convert("RGB").resize((48, 48), Image.Resampling.BILINEAR)
        q = small.quantize(colors=4, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()
        counts = sorted(q.getcolors() or [], reverse=True)
        if counts and pal:
            idx = counts[0][1]
            r, g, b = pal[idx * 3 : idx * 3 + 3]
            return f"#{r:02X}{g:02X}{b:02X}"
    except Exception:
        pass
    return "#8C8275"


def save_resized(
    im: Image.Image,
    out_path: str,
    max_side: int = 1920,
    quality: int = 86,
) -> tuple[int, int, str]:
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    if max(w, h) > max_side:
        scale = max_side / max(w, h)
        w, h = max(1, int(w * scale)), max(1, int(h * scale))
        im = im.resize((w, h), Image.Resampling.LANCZOS)
    dom = _dominant_hex(im)
    im.save(out_path, "JPEG", quality=quality, optimize=True, progressive=True)
    return w, h, dom


class AssetCollector:
    def __init__(self, out_dir: str, max_side: int = 1920, quality: int = 86) -> None:
        self.out_dir = out_dir
        self.max_side = max_side
        self.quality = quality
        self.manifest: list[dict] = []
        self.slides: list[dict] = []
        self.group_ids: dict[str, str] = {}
        self.counter = 0
        os.makedirs(self.out_dir, exist_ok=True)

    def _group_slug(self, group_name: str) -> str:
        key = group_name.strip() or "default"
        if key not in self.group_ids:
            self.group_ids[key] = f"g{len(self.group_ids) + 1:02d}"
        return self.group_ids[key]

    def add_image_bytes(
        self,
        data: bytes,
        original_name: str,
        group: str,
        source_type: str,
    ) -> None:
        try:
            with Image.open(io.BytesIO(data)) as im:
                im.load()
                if im.width < 64 or im.height < 64:
                    return
                self.counter += 1
                gslug = self._group_slug(group)
                out_name = f"{gslug}-{self.counter:03d}.jpg"
                out_path = os.path.join(self.out_dir, out_name)
                w, h, dom = save_resized(im, out_path, self.max_side, self.quality)
                self.manifest.append(
                    {
                        "file": out_name,
                        "group": group or "default",
                        "original_name": original_name,
                        "source_type": source_type,
                        "width": w,
                        "height": h,
                        "ratio": round(w / max(h, 1), 3),
                        "orientation": _orientation(w, h),
                        "dominant_hex": dom,
                    }
                )
        except Exception:
            pass

    def ingest_pdf_bytes(self, pdf_bytes: bytes, label: str) -> None:
        starts = [m.start() for m in re.finditer(b"\xff\xd8\xff", pdf_bytes)]
        idx = 0
        for s in starts:
            end = pdf_bytes.find(b"\xff\xd9", s)
            if end != -1 and end - s > 2000:
                idx += 1
                self.add_image_bytes(
                    pdf_bytes[s : end + 2],
                    f"{label}_pdf_{idx:03d}.jpg",
                    group=label,
                    source_type="pdf",
                )

    def ingest_pptx_bytes(self, pptx_bytes: bytes, label: str) -> None:
        with zipfile.ZipFile(io.BytesIO(pptx_bytes), "r") as zf:
            slide_names = sorted(
                (n for n in zf.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                key=lambda s: int(re.search(r"(\d+)", os.path.basename(s)).group(1)),
            )
            for sname in slide_names:
                try:
                    root = ET.fromstring(zf.read(sname))
                    texts = [
                        el.text.strip()
                        for el in root.iter()
                        if el.tag.endswith("}t") and el.text and el.text.strip()
                    ]
                    slide_num = int(re.search(r"(\d+)", os.path.basename(sname)).group(1))
                    if texts:
                        self.slides.append(
                            {
                                "deck": label,
                                "slide": slide_num,
                                "texts": texts,
                            }
                        )
                except Exception:
                    pass

            media_names = sorted(
                n for n in zf.namelist() if n.startswith("ppt/media/") and not n.endswith("/")
            )
            for mname in media_names:
                ext = os.path.splitext(mname)[1].lower()
                if ext in IMAGE_EXTS:
                    self.add_image_bytes(
                        zf.read(mname),
                        os.path.basename(mname),
                        group=label,
                        source_type="pptx",
                    )

    def ingest_zip_file(self, zip_path: str) -> None:
        base_label = os.path.splitext(os.path.basename(zip_path))[0]
        with zipfile.ZipFile(zip_path, "r") as zf:
            entries = sorted(zf.infolist(), key=lambda i: _decode_zip_name(i))
            for info in entries:
                if info.is_dir():
                    continue
                decoded = _decode_zip_name(info).replace("\\", "/")
                if "__MACOSX" in decoded or os.path.basename(decoded).startswith("."):
                    continue
                parts = [p for p in decoded.split("/") if p]
                fname = parts[-1]
                ext = os.path.splitext(fname)[1].lower()
                group = "/".join(parts[:-1]) if len(parts) > 1 else base_label
                raw = zf.read(info)
                if ext in IMAGE_EXTS:
                    self.add_image_bytes(raw, fname, group=group, source_type="zip-image")
                elif ext == ".pptx":
                    self.ingest_pptx_bytes(raw, os.path.splitext(fname)[0])
                elif ext == ".pdf":
                    self.ingest_pdf_bytes(raw, os.path.splitext(fname)[0])

    def ingest_path(self, path: str) -> None:
        if not path or not os.path.exists(path):
            return
        if os.path.isdir(path):
            root_label = os.path.basename(os.path.abspath(path))
            for cur, dirs, files in os.walk(path):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d != "__MACOSX")
                rel_dir = os.path.relpath(cur, path).replace("\\", "/")
                group = root_label if rel_dir == "." else rel_dir
                for fn in sorted(files):
                    if fn.startswith("."):
                        continue
                    full = os.path.join(cur, fn)
                    ext = os.path.splitext(fn)[1].lower()
                    if ext in IMAGE_EXTS:
                        with open(full, "rb") as f:
                            self.add_image_bytes(f.read(), fn, group=group, source_type="image")
                    elif ext == ".pptx":
                        with open(full, "rb") as f:
                            self.ingest_pptx_bytes(f.read(), os.path.splitext(fn)[0])
                    elif ext == ".pdf":
                        with open(full, "rb") as f:
                            self.ingest_pdf_bytes(f.read(), os.path.splitext(fn)[0])
                    elif ext == ".zip":
                        self.ingest_zip_file(full)
        else:
            ext = os.path.splitext(path)[1].lower()
            stem = os.path.splitext(os.path.basename(path))[0]
            if ext == ".zip":
                self.ingest_zip_file(path)
            elif ext == ".pptx":
                with open(path, "rb") as f:
                    self.ingest_pptx_bytes(f.read(), stem)
            elif ext == ".pdf":
                with open(path, "rb") as f:
                    self.ingest_pdf_bytes(f.read(), stem)
            elif ext in IMAGE_EXTS:
                with open(path, "rb") as f:
                    self.add_image_bytes(
                        f.read(),
                        os.path.basename(path),
                        group="default",
                        source_type="image",
                    )

    def flush(self) -> None:
        manifest_path = os.path.join(self.out_dir, "assets_manifest.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "count": len(self.manifest),
                    "groups": list(self.group_ids.keys()),
                    "assets": self.manifest,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
        if self.slides:
            slides_path = os.path.join(self.out_dir, "slides_text.json")
            with open(slides_path, "w", encoding="utf-8") as f:
                json.dump(self.slides, f, ensure_ascii=False, indent=2)
        print(
            f"Extracted {len(self.manifest)} images across {len(self.group_ids)} group(s)"
            + (f", {len(self.slides)} slide text block(s)" if self.slides else "")
            + f" -> {self.out_dir}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Universal H5 asset intake for ZIPs, image folders, PPTX, and PDF decks."
    )
    parser.add_argument(
        "--input",
        action="append",
        default=[],
        help="Input file or folder (.zip, directory, .pptx, .pdf, or image). Repeatable.",
    )
    parser.add_argument("--renders-dir", help="Directory containing raw renders or image subfolders")
    parser.add_argument("--zip", dest="zip_file", help="ZIP archive containing images/PPTX/PDF")
    parser.add_argument("--pptx", help="PPTX deck to extract media and slide text from")
    parser.add_argument("--pdf", help="PDF file to scan for embedded JPEGs")
    parser.add_argument("--out-dir", required=True, help="Output assets directory")
    parser.add_argument("--max-side", type=int, default=1920, help="Max image dimension")
    parser.add_argument("--quality", type=int, default=86, help="JPEG quality (1-95)")
    args = parser.parse_args()

    collector = AssetCollector(args.out_dir, max_side=args.max_side, quality=args.quality)
    targets = list(args.input)
    for opt in (args.renders_dir, args.zip_file, args.pptx, args.pdf):
        if opt:
            targets.append(opt)
    for t in targets:
        collector.ingest_path(t)
    collector.flush()


if __name__ == "__main__":
    main()
