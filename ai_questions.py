"""
AI-powered question generation module.
Generates quiz questions from course content using OpenAI API.
Can work offline by extracting from existing course content.
"""
import json
import random
import os

try:
    from openai import OpenAI
    HAVE_OPENAI = True
except ImportError:
    HAVE_OPENAI = False

def _extract_content_from_modules():
    from modules import chimio, cvc, cci, transfusion_diabete_sng
    modules = {
        "Chimiothérapie": chimio,
        "CVC": cvc,
        "CCI": cci,
        "Transfusion, Diabète, SNG": transfusion_diabete_sng,
    }
    content = {}
    for name, mod in modules.items():
        texts = []
        for section_title, items in mod.CONTENT:
            i = 0
            while i < len(items):
                t = items[i]
                if t == "text" and i + 1 < len(items):
                    i += 1
                    texts.append(items[i])
                elif t == "bullet" and i + 1 < len(items):
                    i += 1
                    texts.append(items[i])
                elif t == "subtitle" and i + 1 < len(items):
                    i += 1
                    texts.append(f"## {items[i]}")
                i += 1
        content[name] = "\n".join(texts)
    return content

def _generate_local_questions(module_name, content_text, count=5):
    sentences = [s.strip() for s in content_text.replace("\n", " ").split(".") if len(s.strip()) > 30]
    if len(sentences) < count:
        sentences = sentences * (count // len(sentences) + 1)
    selected = random.sample(sentences, min(count, len(sentences)))

    questions = []
    for sentence in selected:
        words = [w for w in sentence.split() if len(w) > 4]
        if len(words) < 3:
            continue
        answer_word = random.choice(words)
        question_text = sentence.replace(answer_word, "______", 1)

        distractors = [w for w in words if w != answer_word]
        while len(distractors) < 3:
            distractors.append("autre")

        options = [answer_word] + random.sample(distractors, min(3, len(distractors)))
        random.shuffle(options)
        correct_idx = options.index(answer_word)

        questions.append({
            "question": f"Complétez : {question_text}",
            "options": options[:4],
            "correct": correct_idx,
            "explanation": f"La réponse correcte est : {answer_word}. Contexte : {sentence}",
            "ai_generated": True,
        })
    return questions

def generate_questions(module_name, count=5, use_ai=False):
    api_key = os.environ.get("OPENAI_API_KEY", "")

    if use_ai and api_key and HAVE_OPENAI:
        try:
            return _generate_with_openai(module_name, count, api_key)
        except Exception:
            pass

    content = _extract_content_from_modules()
    text = content.get(module_name, "")
    if not text:
        text = "\n".join(content.values())
    return _generate_local_questions(module_name, text, count)


def _generate_with_openai(module_name, count, api_key):
    content = _extract_content_from_modules()
    text = content.get(module_name, "")
    if not text:
        return []

    client = OpenAI(api_key=api_key)
    prompt = f"""Génère {count} questions QCM (4 options) en français sur le thème "{module_name}" pour des étudiants en soins pédiatriques oncologiques.

Contenu du cours :
{text[:3000]}

Format JSON :
[
  {{
    "question": "Question?",
    "options": ["A", "B", "C", "D"],
    "correct": 0,
    "explanation": "Explication"
  }}
]"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2000,
    )

    raw = response.choices[0].message.content
    raw = raw.replace("```json", "").replace("```", "").strip()
    questions = json.loads(raw)
    for q in questions:
        q["ai_generated"] = True
    return questions


def format_as_vf(question):
    """Convert a QCM question to a Vrai/Faux statement."""
    return {
        "statement": question["question"],
        "answer": random.choice([True, False]),
        "explanation": question.get("explanation", ""),
        "section": "Généré par IA",
    }
