import random
import importlib
import re

MOD_IMPORT = {
    "Chimiothérapie": "chimio",
    "CVC": "cvc",
    "CCI": "cci",
    "Transfusion, Diabète, SNG": "transfusion_diabete_sng",
}

ALL_MODULES = list(MOD_IMPORT.keys())

_OPPOSITES = [
    ("augmente", "diminue"), ("augmentation", "diminution"),
    ("augmenter", "diminuer"), ("élève", "abaisse"),
    ("élevée", "faible"), ("élevé", "faible"),
    ("doit", "ne doit pas"), ("avant", "après"),
    ("tous les jours", "une fois par semaine"),
    ("toutes les 24 heures", "toutes les 72 heures"),
    ("tous les 8 jours", "tous les 2 jours"),
    ("tous les 2 jours", "tous les 8 jours"),
    ("≥", "<"), ("≤", ">"),
    ("maximum", "minimum"),
    ("au moins", "moins de"),
    ("obligatoire", "optionnel"),
    ("centrale", "périphérique"),
    ("interne", "externe"),
    ("locale", "générale"),
    ("aiguë", "chronique"),
    ("stérile", "non stérile"),
]

_PLAUSIBLE_SWAPS = [
    ("gants en nitrile", "gants en latex"),
    ("gants stériles", "gants non stériles"),
    ("NaCl 0,9%", "NaCl 0,45%"),
    ("sérum physiologique", "sérum glucose"),
    ("Chlorhexidine", "Bétadine"),
    ("Bétadine", "Chlorhexidine"),
    ("veine cave supérieure", "veine cave inférieure"),
    ("veine jugulaire", "veine fémorale"),
    ("veine sous-clavière", "veine jugulaire"),
    ("sous anesthésie locale", "sous anesthésie générale"),
    ("anesthésie locale", "anesthésie générale"),
]


def _load_module(name):
    key = MOD_IMPORT[name]
    mod = importlib.import_module(f"modules.{key}")
    return mod.TITLE, mod.CONTENT


def _extract_facts(content):
    facts = []
    for section_title, items in content:
        subtitle = None
        i = 0
        while i < len(items):
            t = items[i]
            if t == "subtitle" and i + 1 < len(items):
                i += 1
                subtitle = items[i]
            elif t == "bullet" and i + 1 < len(items):
                i += 1
                facts.append({"text": items[i], "section": section_title, "subtitle": subtitle})
            elif t == "text" and i + 1 < len(items):
                i += 1
                txt = items[i]
                sentences = [s.strip() for s in txt.split(".") if len(s.strip()) > 20]
                for s in sentences:
                    facts.append({"text": s + ".", "section": section_title, "subtitle": subtitle})
            i += 1
    return facts


def _make_false(text):
    t = text
    for a, b in _PLAUSIBLE_SWAPS:
        if a in t:
            return t.replace(a, b, 1)
        if b in t:
            return t.replace(b, a, 1)
    for a, b in _OPPOSITES:
        pattern = re.compile(re.escape(a), re.IGNORECASE)
        if pattern.search(t):
            return pattern.sub(b, t, count=1)
        pattern = re.compile(re.escape(b), re.IGNORECASE)
        if pattern.search(t):
            return pattern.sub(a, t, count=1)
    if "ne" not in t and ("est" in t.lower() or "sont" in t.lower()):
        t = re.sub(r"\best\b", "n'est pas", t, count=1, flags=re.IGNORECASE)
        return t
    if "peut" in t.lower() or "peuvent" in t.lower():
        t = re.sub(r"\bpeut\b", "ne peut pas", t, count=1, flags=re.IGNORECASE)
        return t
    if len(t) > 30:
        mid = len(t) // 2
        t = t[:mid] + " PAS " + t[mid:]
    return t


def generate_vf(module_name, count=10):
    _, content = _load_module(module_name)
    facts = _extract_facts(content)
    if not facts:
        return []
    random.shuffle(facts)
    selected = facts[:min(count, len(facts))]
    questions = []
    for f in selected:
        is_true = random.random() < 0.5
        if is_true:
            statement = f["text"]
        else:
            statement = _make_false(f["text"])
        questions.append({
            "statement": statement,
            "answer": is_true,
            "explanation": f["text"],
            "section": f["section"],
        })
    if len(questions) < count:
        extra = facts[len(selected):min(count, len(facts))]
        for f in extra:
            is_true = random.random() < 0.5
            questions.append({
                "statement": f["text"] if is_true else _make_false(f["text"]),
                "answer": is_true,
                "explanation": f["text"],
                "section": f["section"],
            })
    random.shuffle(questions)
    return questions[:count]


def generate_vf_all(count=20):
    all_q = []
    for mod in ALL_MODULES:
        all_q.extend(generate_vf(mod, count=10))
    random.shuffle(all_q)
    return all_q[:count]
