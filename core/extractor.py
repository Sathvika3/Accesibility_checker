from bs4 import BeautifulSoup
from typing import Dict, List

def extract_page_data(html: str) -> Dict[str, List[dict]]:
    """
    Extract images, buttons, inputs, and text blocks from HTML.
    """
    soup = BeautifulSoup(html, "html.parser")
    
    # Images
    images = []
    for img in soup.find_all("img"):
        images.append({
            "src": img.get("src"),
            "alt": img.get("alt"),
            "role": img.get("role")
        })

    # Buttons
    buttons = []
    for btn in soup.find_all(["button"]):
        name = btn.get_text(strip=True)
        aria_label = btn.get("aria-label")
        buttons.append({
            "text": name,
            "ariaLabel": aria_label,
            "name": name or aria_label
        })

    # Inputs
    inputs = []
    for inp in soup.find_all(["input","textarea","select"]):
        type_attr = inp.get("type","text")
        aria = inp.get("aria-label")
        placeholder = inp.get("placeholder")
        label_text = None
        # label[for]
        id_attr = inp.get("id")
        if id_attr:
            label = soup.find("label", {"for": id_attr})
            if label:
                label_text = label.get_text(strip=True)
        # parent label
        if not label_text:
            parent_label = inp.find_parent("label")
            if parent_label:
                label_text = parent_label.get_text(strip=True)
        name = label_text or aria or placeholder
        inputs.append({
            "type": type_attr,
            "label": label_text,
            "ariaLabel": aria,
            "placeholder": placeholder,
            "name": name
        })

    # Text blocks
    texts = []
    for el in soup.find_all(["p","span","a","li","div","h1","h2","h3","h4","h5","h6"]):
        text_content = el.get_text(strip=True)
        if not text_content:
            continue
        style = el.get("style","")
        color = None
        background = None
        font_size = None
        font_weight = None
        # crude inline style parsing
        for s in style.split(";"):
            if ":" not in s: continue
            k,v = s.split(":",1)
            k,v = k.strip().lower(), v.strip()
            if k=="color": color=v
            elif k=="background-color": background=v
            elif k=="font-size": font_size=v
            elif k=="font-weight": font_weight=v
        texts.append({
            "text": text_content,
            "color": color,
            "backgroundColor": background,
            "fontSize": font_size,
            "fontWeight": font_weight
        })

    return {
        "images": images,
        "buttons": buttons,
        "inputs": inputs,
        "texts": texts
    }
