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


def _extract_cards(content):
    cards = []
    for section_title, items in content:
        subtitle = None
        i = 0
        while i < len(items):
            t = items[i]
            if t == "subtitle" and i + 1 < len(items):
                i += 1
                subtitle = items[i]
                cards.append({"term": subtitle, "definition": "", "category": section_title, "is_title": True})
            elif t == "bullet" and i + 1 < len(items):
                i += 1
                bullet = items[i]
                parts = bullet.split(":", 1)
                if len(parts) == 2 and len(parts[0]) < 60:
                    cards.append({
                        "term": parts[0].strip(),
                        "definition": parts[1].strip().lstrip("— "),
                        "category": section_title,
                        "is_title": False,
                    })
                else:
                    first_words = " ".join(bullet.split()[:6])
                    cards.append({
                        "term": first_words + "...",
                        "definition": bullet,
                        "category": section_title,
                        "is_title": False,
                    })
            elif t == "text" and i + 1 < len(items):
                i += 1
                txt = items[i]
                if len(txt) > 30:
                    key_terms = [w for w in txt.split() if w[0].isupper() and len(w) > 3]
                    if key_terms:
                        term = key_terms[0]
                    else:
                        term = " ".join(txt.split()[:3]) + "..."
                    cards.append({
                        "term": term,
                        "definition": txt[:300],
                        "category": section_title,
                        "is_title": False,
                    })
            i += 1
    return cards


def generate_flashcards(module_name):
    _, content = _load_module(module_name)
    cards = _extract_cards(content)
    random.shuffle([c for c in cards if not c["is_title"]])
    return cards


def generate_flashcards_all():
    all_cards = []
    for mod in ALL_MODULES:
        all_cards.extend(generate_flashcards(mod))
    random.shuffle(all_cards)
    return all_cards
