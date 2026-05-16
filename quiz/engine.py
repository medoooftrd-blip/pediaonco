import json
import random
import os

QUESTIONS_DIR = os.path.join(os.path.dirname(__file__))

QUESTION_FILES = {
    "Chimiothérapie": os.path.join(QUESTIONS_DIR, "questions_chimio.json"),
    "CVC": os.path.join(QUESTIONS_DIR, "questions_cvc.json"),
    "CCI": os.path.join(QUESTIONS_DIR, "questions_cci.json"),
    "Transfusion, Diabète, SNG": os.path.join(QUESTIONS_DIR, "questions_transfusion_diabete_sng.json"),
}

def load_questions(module_name):
    path = QUESTION_FILES.get(module_name)
    if not path or not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def save_questions(module_name, questions):
    path = QUESTION_FILES.get(module_name)
    if not path:
        return False
    with open(path, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)
    return True

def add_question(module_name, question_data):
    questions = load_questions(module_name)
    questions.append(question_data)
    return save_questions(module_name, questions)

def delete_question(module_name, index):
    questions = load_questions(module_name)
    if 0 <= index < len(questions):
        questions.pop(index)
        return save_questions(module_name, questions)
    return False

def get_quiz(module_name, shuffle=True):
    questions = load_questions(module_name)
    if shuffle:
        random.shuffle(questions)
        for q in questions:
            opts = list(enumerate(q["options"]))
            random.shuffle(opts)
            idx_map = {}
            shuffled = []
            for new_idx, (orig_idx, text) in enumerate(opts):
                shuffled.append(text)
                idx_map[new_idx] = orig_idx
            q["options"] = shuffled
            q["correct"] = idx_map[q["correct"]]
            q["_idx_map"] = idx_map
    return questions
