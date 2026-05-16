import random
import importlib

MOD_IMPORT = {
    "Chimiothérapie": "chimio",
    "CVC": "cvc",
    "CCI": "cci",
    "Transfusion, Diabète, SNG": "transfusion_diabete_sng",
}

ALL_MODULES = list(MOD_IMPORT.keys())


def _load_module(name):
    key = MOD_IMPORT[name]
    mod = importlib.import_module(f"modules.{key}")
    return mod.TITLE, mod.CONTENT


def _extract_categories(content, min_items=2):
    categories = []
    for section_title, items in content:
        subtitle = None
        bullets = []
        i = 0
        while i < len(items):
            t = items[i]
            if t == "subtitle" and i + 1 < len(items):
                i += 1
                if bullets and subtitle and len(bullets) >= min_items:
                    categories.append({"name": subtitle, "items": bullets})
                subtitle = items[i]
                bullets = []
            elif t == "bullet" and i + 1 < len(items):
                i += 1
                bullets.append(items[i])
            i += 1
        if bullets and subtitle and len(bullets) >= min_items:
            categories.append({"name": subtitle, "items": bullets})
        elif bullets and len(bullets) >= min_items:
            categories.append({"name": section_title, "items": bullets})
    return categories


def _extract_sections(content, min_items=2):
    sections = []
    for section_title, items in content:
        bullets = []
        i = 0
        while i < len(items):
            t = items[i]
            if t == "bullet" and i + 1 < len(items):
                i += 1
                bullets.append(items[i])
            i += 1
        if len(bullets) >= min_items:
            sections.append({"name": section_title, "items": bullets})
    return sections


def generate_matching(module_name, num_categories=3, items_per=3):
    _, content = _load_module(module_name)
    categories = _extract_categories(content)
    if len(categories) < 2:
        categories = _extract_sections(content)
    if len(categories) < 2:
        return None

    random.shuffle(categories)
    selected = categories[:min(num_categories, len(categories))]

    all_items = []
    for cat in selected:
        chosen = random.sample(cat["items"], min(items_per, len(cat["items"])))
        for item in chosen:
            all_items.append({
                "text": item,
                "category": cat["name"],
            })

    random.shuffle(all_items)
    cat_names = [c["name"] for c in selected]

    return {
        "module": module_name,
        "categories": cat_names,
        "items": all_items,
    }


def generate_matching_all(num_categories=3, items_per=3):
    for mod in ALL_MODULES:
        result = generate_matching(mod, num_categories, items_per)
        if result:
            return result
    return None
