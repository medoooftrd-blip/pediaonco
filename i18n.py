FR = {
    "app_title": "PédiaOnco",
    "app_subtitle": "Apprentissage — Soins pédiatriques en oncologie",
    "student": "Je suis étudiant",
    "teacher": "Je suis enseignant",
    "student_desc": "Accéder aux cours, quiz et suivre ma progression",
    "teacher_desc": "Gérer les cours, questions, quiz et voir les résultats",
    "login": "Se connecter",
    "logout": "Déconnexion",
    "teacher_access": "Accès enseignant",
    "password": "Mot de passe",
    "username": "Nom d'utilisateur",
    "dashboard": "Tableau de bord",
    "progress": "Progression",
    "modules": "Modules d'apprentissage",
    "quiz": "Quiz",
    "final_exam": "Examen final",
    "courses": "Cours (PDF)",
    "games": "Jeux éducatifs",
    "vrai_faux": "Vrai / Faux",
    "flashcards": "Cartes éclair",
    "matching": "Association",
    "report": "Rapport PDF",
    "certificate": "Certificat",
    "search": "Rechercher dans les cours",
    "notes": "Notes",
    "badges": "Badges",
    "settings": "Paramètres",
    "theme": "Thème",
    "light": "Clair",
    "dark": "Sombre",
    "language": "Langue",
    "french": "Français",
    "arabic": "العربية",
    "score": "Score",
    "correct": "Correct",
    "incorrect": "Incorrect",
    "next": "Suivant",
    "previous": "Précédent",
    "results": "Résultats",
    "retry": "Réessayer",
    "back": "Retour",
    "save": "Enregistrer",
    "delete": "Supprimer",
    "cancel": "Annuler",
    "confirm": "Confirmer",
    "welcome_back": "Bon retour",
    "last_session": "Dernière session",
    "no_data": "Aucune donnée disponible",
    "search_results": "Résultats de recherche",
    "no_results": "Aucun résultat trouvé",
    "placeholder_search": "Rechercher un mot-clé...",
    "modules_covered": "Modules validés",
    "average_score": "Score moyen",
    "quiz_count": "Quiz complétés",
}

AR = {
    "app_title": "بيدياونكو",
    "app_subtitle": "التعلم - رعاية مرضى السرطان لدى الأطفال",
    "student": "أنا طالب",
    "teacher": "أنا أستاذ",
    "student_desc": "الوصول إلى الدورات والاختبارات ومتابعة تقدمي",
    "teacher_desc": "إدارة الدورات والأسئلة والاختبارات وعرض النتائج",
    "login": "تسجيل الدخول",
    "logout": "تسجيل الخروج",
    "teacher_access": "دخول الأستاذ",
    "password": "كلمة المرور",
    "username": "اسم المستخدم",
    "dashboard": "لوحة التحكم",
    "progress": "التقدم",
    "modules": "وحدات التعلم",
    "quiz": "اختبار",
    "final_exam": "الامتحان النهائي",
    "courses": "الدروس (PDF)",
    "games": "الألعاب التعليمية",
    "vrai_faux": "صواب / خطأ",
    "flashcards": "بطاقات تعليمية",
    "matching": "مطابقة",
    "report": "تقرير PDF",
    "certificate": "شهادة",
    "search": "البحث في الدروس",
    "notes": "ملاحظات",
    "badges": "الشارات",
    "settings": "الإعدادات",
    "theme": "المظهر",
    "light": "فاتح",
    "dark": "داكن",
    "language": "اللغة",
    "french": "الفرنسية",
    "arabic": "العربية",
    "score": "النتيجة",
    "correct": "صحيح",
    "incorrect": "خطأ",
    "next": "التالي",
    "previous": "السابق",
    "results": "النتائج",
    "retry": "إعادة المحاولة",
    "back": "رجوع",
    "save": "حفظ",
    "delete": "حذف",
    "cancel": "إلغاء",
    "confirm": "تأكيد",
    "welcome_back": "مرحبًا بعودتك",
    "last_session": "آخر جلسة",
    "no_data": "لا توجد بيانات",
    "search_results": "نتائج البحث",
    "no_results": "لا توجد نتائج",
    "placeholder_search": "ابحث عن كلمة...",
    "modules_covered": "الوحدات المكتملة",
    "average_score": "متوسط الدرجات",
    "quiz_count": "الاختبارات المكتملة",
}

_current_lang = "fr"

def set_language(lang):
    global _current_lang
    if lang in ("fr", "ar"):
        _current_lang = lang

def get_language():
    return _current_lang

def t(key):
    d = AR if _current_lang == "ar" else FR
    return d.get(key, key)

def is_rtl():
    return _current_lang == "ar"

def dir_attr():
    return 'dir="rtl"' if is_rtl() else ''

def lang_attr():
    return "ar" if is_rtl() else "fr"
