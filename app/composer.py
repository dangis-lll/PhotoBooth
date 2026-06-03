import json
from PIL import Image
from pathlib import Path


TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def compose(photo_paths: list[str], template_name: str, output_path: str) -> str:
    tpl_path = TEMPLATES_DIR / f"{template_name}.json"
    tpl = json.loads(tpl_path.read_text())

    canvas_w, canvas_h = tpl["canvas"]
    canvas = Image.new("RGB", (canvas_w, canvas_h), (255, 255, 255))

    slots = tpl["slots"]
    for i, slot in enumerate(slots):
        photo_path = photo_paths[i % len(photo_paths)]
        img = Image.open(photo_path)
        img = _crop_to_fit(img, slot["w"], slot["h"])
        canvas.paste(img, (slot["x"], slot["y"]))

    canvas.save(output_path, "JPEG", quality=95)
    return output_path


def _crop_to_fit(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = img.size
    scale = max(target_w / src_w, target_h / src_h)
    new_w = int(src_w * scale)
    new_h = int(src_h * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return img.crop((left, top, left + target_w, top + target_h))
