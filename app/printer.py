import logging

log = logging.getLogger(__name__)

try:
    import win32print
    import win32ui
    from PIL import Image, ImageWin
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    log.warning("pywin32 not installed — printing disabled")


def get_printers() -> list[str]:
    if not HAS_WIN32:
        return []
    flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    return [p[2] for p in win32print.EnumPrinters(flags)]


def print_image(image_path: str, printer_name: str | None = None):
    if not HAS_WIN32:
        raise RuntimeError("pywin32 not available")

    if printer_name is None:
        printer_name = win32print.GetDefaultPrinter()

    hdc = win32ui.CreateDC()
    hdc.CreatePrinterDC(printer_name)
    hdc.StartDoc(image_path)
    hdc.StartPage()

    printable_w = hdc.GetDeviceCaps(110)  # HORZRES
    printable_h = hdc.GetDeviceCaps(111)  # VERTRES

    img = Image.open(image_path).convert("RGB")
    img_w, img_h = img.size
    scale = min(printable_w / img_w, printable_h / img_h)
    new_w = int(img_w * scale)
    new_h = int(img_h * scale)
    offset_x = (printable_w - new_w) // 2
    offset_y = (printable_h - new_h) // 2

    img = img.resize((new_w, new_h), Image.LANCZOS)
    dib = ImageWin.Dib(img)
    dib.draw(hdc.GetHandleOutput(),
             (offset_x, offset_y, offset_x + new_w, offset_y + new_h))

    hdc.EndPage()
    hdc.EndDoc()
    hdc.DeleteDC()
