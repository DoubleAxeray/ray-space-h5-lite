"""
ray-space-h5-lite — Standalone Offline HTML Bundler (MIT License)
Author: RAYMOND王 <RAYMONDAIX@outlook.com>

Bundle an H5 project directory into a single standalone offline HTML file.
"""
import argparse
import base64
import os
import re

MIME_MAP = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "gif": "image/gif",
    "svg": "image/svg+xml",
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Bundle H5 project into a single HTML file.")
    parser.add_argument("--src-dir", required=True, help="H5 project root containing index.html")
    parser.add_argument("--out-file", required=True, help="Output standalone HTML file path")
    args = parser.parse_args()

    with open(os.path.join(args.src_dir, "index.html"), encoding="utf-8") as f:
        html = f.read()

    b64_cache: dict[str, str] = {}

    def to_data_uri(rel_asset: str) -> str:
        rel_asset = rel_asset.strip()
        if rel_asset not in b64_cache:
            p = os.path.join(args.src_dir, "assets", *rel_asset.split("/"))
            with open(p, "rb") as f:
                data = f.read()
            ext = os.path.splitext(rel_asset)[1].lower().lstrip(".")
            mime = MIME_MAP.get(ext, "image/jpeg")
            b64_cache[rel_asset] = f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
        return b64_cache[rel_asset]

    css_parts = []
    for css_name in ("tokens.css", "main.css"):
        css_path = os.path.join(args.src_dir, "styles", css_name)
        if os.path.isfile(css_path):
            with open(css_path, encoding="utf-8") as f:
                css_parts.append(f.read())
    combined_css = "\n".join(css_parts)
    combined_css = re.sub(
        r"url\(['\"]?\.\./assets/([^'\"\)\s]+)['\"]?\)",
        lambda m: f"url('{to_data_uri(m.group(1))}')",
        combined_css,
    )

    js_path = os.path.join(args.src_dir, "scripts", "app.js")
    app_js = open(js_path, encoding="utf-8").read() if os.path.isfile(js_path) else ""

    html = re.sub(r'<link\s+rel="stylesheet"\s+href="\./styles/tokens\.css"\s*/?>', "", html)
    html = re.sub(
        r'<link\s+rel="stylesheet"\s+href="\./styles/main\.css"\s*/?>',
        f"<style>\n{combined_css}\n</style>",
        html,
    )
    html = re.sub(r'<script\s+src="\./scripts/app\.js"[^>]*></script>', "", html)
    html = html.replace("</body>", f"<script>\n{app_js}\n</script>\n</body>")
    html = re.sub(r"\./assets/([^\"'()<>\s]+)", lambda m: to_data_uri(m.group(1)), html)

    leftover = re.findall(r"(?:\./assets/|\.\./assets/|\./styles/|\./scripts/)", html)
    assert not leftover, f"Leftover relative paths: {leftover}"

    credit_comment = "<!-- Built with ray-space-h5-lite (MIT) | Author: RAYMOND王 (RAYMONDAIX@outlook.com) -->"
    if "<head>" in html:
        html = html.replace("<head>", f"<head>\n{credit_comment}", 1)
    else:
        html = credit_comment + "\n" + html

    with open(args.out_file, "w", encoding="utf-8") as f:
        f.write(html)

    size_mb = os.path.getsize(args.out_file) / (1024 * 1024)
    print(f"Bundled: {args.out_file} ({size_mb:.2f} MB), embedded assets: {len(b64_cache)}")


if __name__ == "__main__":
    main()
