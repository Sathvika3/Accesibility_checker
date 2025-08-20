from typing import Dict, List, Any
import re

# ----------------------
# Helper functions
# ----------------------

def _is_decorative_image(role: str) -> bool:
    return role.strip().lower() in ("presentation", "none") if role else False

def _is_weak_alt(alt: str) -> bool:
    if not alt:
        return True
    alt = alt.strip().lower()
    return alt in ("image", "img", "photo", "logo", "banner", "picture")

# ----------------------
# Rule validators
# ----------------------

def check_alt_text(images: List[Dict[str, Any]]) -> Dict[str, Any]:
    failed = []
    for img in images:
        role = img.get("role", "")
        if _is_decorative_image(role):
            continue
        alt = img.get("alt", "")
        if _is_weak_alt(alt):
            failed.append(f"Image src='{img.get('src','[inline]')}' alt='{alt}'")
    return {
        "rule": "WCAG 1.1.1 — Images must have meaningful alt text",
        "passed": len(failed) == 0,
        "failed_items": failed,
        "summary": "All images include useful alt text." if not failed else f"{len(failed)} image(s) missing or weak alt text."
    }

def check_control_labels(buttons: List[Dict[str, Any]], inputs: List[Dict[str, Any]]) -> Dict[str, Any]:
    failed = []
    # Buttons
    for b in buttons:
        name = (b.get("name") or "").strip()
        if not name:
            failed.append(f"Button (no accessible name) text='{b.get('text')}'")
    # Inputs
    for i in inputs:
        name = (i.get("name") or "").strip()
        if not name:
            failed.append(f"Input[{i.get('type','text')}] no accessible name, label='{i.get('label')}', placeholder='{i.get('placeholder')}'")
    return {
        "rule": "WCAG 4.1.2 — Controls must have accessible names",
        "passed": len(failed) == 0,
        "failed_items": failed,
        "summary": "All buttons/inputs have accessible names." if not failed else f"{len(failed)} control(s) missing accessible names."
    }

def _parse_rgb(color: str):
    """Parse CSS rgb/rgba or hex colors into (r,g,b)"""
    if not color:
        return (255, 255, 255)
    color = color.strip().lower()
    # hex
    m = re.match(r"#([0-9a-f]{6})", color)
    if m:
        h = m.group(1)
        return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))
    # rgb/rgba
    m = re.match(r"rgba?\(([^)]+)\)", color)
    if m:
        parts = m.group(1).split(",")
        try:
            r = int(float(parts[0]))
            g = int(float(parts[1]))
            b = int(float(parts[2]))
            return (r,g,b)
        except:
            return (255,255,255)
    return (255,255,255)

def _relative_luminance(rgb):
    def chan(c):
        c = c/255.0
        return c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    r,g,b = rgb
    return 0.2126*chan(r) + 0.7152*chan(g) + 0.0722*chan(b)

def _contrast_ratio(fg, bg):
    L1 = _relative_luminance(fg)
    L2 = _relative_luminance(bg)
    Lmax, Lmin = max(L1,L2), min(L1,L2)
    return (Lmax+0.05)/(Lmin+0.05)

def check_color_contrast(texts: List[Dict[str, Any]]) -> Dict[str, Any]:
    failed = []
    for t in texts:
        txt = t.get("text","").strip()
        if not txt:
            continue
        fg = _parse_rgb(t.get("color"))
        bg = _parse_rgb(t.get("backgroundColor"))
        ratio = _contrast_ratio(fg,bg)
        # detect large text
        try:
            size_px = float(re.sub("[^0-9.]","", t.get("fontSize","16px")))
        except:
            size_px = 16
        is_bold = False
        try:
            fw = int(re.sub("[^0-9]","",t.get("fontWeight","400")))
            is_bold = fw>=700
        except:
            pass
        large_text = size_px >= 24 or (size_px >= 18.66 and is_bold)
        threshold = 3.0 if large_text else 4.5
        if ratio < threshold:
            failed.append(f"'{txt[:40]}...' contrast={ratio:.2f} (threshold {threshold})")
    return {
        "rule": "WCAG 1.4.3 — Text contrast ratio ≥ 4.5:1 (3:1 for large text)",
        "passed": len(failed)==0,
        "failed_items": failed,
        "summary": "All visible text meets contrast thresholds." if not failed else f"{len(failed)} text block(s) below contrast threshold."
    }

# ----------------------
# Run all rules together
# ----------------------

def run_all_rules(extracted: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Pass in the extracted page content dict with keys:
    images, buttons, inputs, texts
    Returns a list of dicts with rule validation results
    """
    return [
        check_alt_text(extracted.get("images", [])),
        check_control_labels(extracted.get("buttons", []), extracted.get("inputs", [])),
        check_color_contrast(extracted.get("texts", []))
    ]
