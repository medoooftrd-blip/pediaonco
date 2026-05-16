import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    import qrcode
    from io import BytesIO
    HAVE_QR = True
except ImportError:
    HAVE_QR = False

REPORT_DIR = os.path.join(os.path.dirname(__file__), "reports")

PRIMARY = HexColor("#1a3a5c")
ACCENT = HexColor("#2196F3")
GREEN = HexColor("#2e7d32")
RED = HexColor("#c62828")

def build_pie_chart(score, total, filename):
    fig, ax = plt.subplots(figsize=(3, 3))
    correct = score
    wrong = total - score
    if correct == 0 and wrong == 0:
        correct, wrong = 1, 1
    ax.pie(
        [correct, wrong],
        labels=["Correctes", "Incorrectes"],
        autopct="%1.0f%%",
        colors=["#4CAF50", "#f44336"],
        startangle=90,
        textprops={"fontsize": 10, "weight": "bold"},
    )
    ax.set_title(f"Score: {score}/{total}", fontsize=12, weight="bold", color="#1a3a5c")
    fig.tight_layout()
    fig.savefig(filename, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)

def generate_report(student_name, modules_progress, sessions, output_path=None):
    os.makedirs(REPORT_DIR, exist_ok=True)
    if output_path is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(REPORT_DIR, f"rapport_{student_name}_{ts}.pdf")

    doc = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("CustomTitle", parent=styles["Title"], fontSize=22, textColor=PRIMARY, spaceAfter=4*mm, alignment=TA_CENTER)
    subtitle_style = ParagraphStyle("Subtitle", parent=styles["Normal"], fontSize=11, textColor=HexColor("#666666"), alignment=TA_CENTER, spaceAfter=10*mm)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=14, textColor=PRIMARY, spaceBefore=8*mm, spaceAfter=4*mm)
    normal = ParagraphStyle("CustomNormal", parent=styles["Normal"], fontSize=10, leading=14, spaceAfter=3*mm)
    cell = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=9, leading=12)

    elements = []
    elements.append(Paragraph("PédiaOnco", title_style))
    elements.append(Paragraph(f"Rapport d'apprentissage — {student_name}<br/>Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", subtitle_style))
    elements.append(Spacer(1, 4*mm))

    elements.append(Paragraph("Progression par module", h2))
    progress_data = [["Module", "Score", "Questions", "Dernier accès"]]
    for p in modules_progress:
        progress_data.append([
            Paragraph(p["module_name"], cell),
            Paragraph(f"{p['last_score']:.0f}%" if p["last_score"] else "—", cell),
            Paragraph(f"{p['questions_correct']}/{p['questions_answered']}", cell),
            Paragraph(p["last_accessed"] or "—", cell),
        ])
    t = Table(progress_data, colWidths=[80*mm, 30*mm, 35*mm, 45*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#F5F7FA"), HexColor("#FFFFFF")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 6*mm))

    elements.append(Paragraph("Sessions de quiz", h2))
    if sessions:
        sess_data = [["Module", "Score", "Date"]]
        for s in sessions:
            sess_data.append([Paragraph(s["module_name"], cell), Paragraph(f"{s['score']}/{s['total']}", cell), Paragraph(s["completed_at"], cell)])
        st = Table(sess_data, colWidths=[80*mm, 35*mm, 75*mm])
        st.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
            ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#FFFFFF")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#F0F7FF"), HexColor("#FFFFFF")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(st)
        last = sessions[0]
        chart_path = os.path.join(REPORT_DIR, f"_chart_{student_name}.png")
        build_pie_chart(last["score"], last["total"], chart_path)
        elements.append(Spacer(1, 6*mm))
        elements.append(Paragraph(f"Dernier quiz — {last['module_name']}", h2))
        elements.append(RLImage(chart_path, width=120*mm, height=100*mm))
    else:
        elements.append(Paragraph("Aucune session de quiz enregistrée.", normal))

    elements.append(Spacer(1, 10*mm))
    elements.append(Paragraph(
        "PédiaOnco — Outil d'apprentissage en soins pédiatriques<br/>Basé sur le cours du Pr TARRAD Mohammed",
        ParagraphStyle("Footer", parent=normal, fontSize=8, textColor=HexColor("#999999"), alignment=TA_CENTER)
    ))
    doc.build(elements)
    return output_path

def generate_certificate(student_name, avg_score, modules_progress, output_path=None):
    os.makedirs(REPORT_DIR, exist_ok=True)
    if output_path is None:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(REPORT_DIR, f"certificat_{student_name}_{ts}.pdf")

    doc = SimpleDocTemplate(output_path, pagesize=A4, leftMargin=2.5*cm, rightMargin=2.5*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()

    border_style = ParagraphStyle("BorderStyle", parent=styles["Title"],
        fontSize=28, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=4*mm,
        borderWidth=2, borderColor=PRIMARY, borderPadding=10,
    )
    title_style = ParagraphStyle("CertTitle", parent=styles["Title"], fontSize=26, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=6*mm)
    subtitle_style = ParagraphStyle("Sub", parent=styles["Normal"], fontSize=12, textColor=HexColor("#555555"), alignment=TA_CENTER, spaceAfter=8*mm)
    body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=13, leading=20, alignment=TA_CENTER, spaceAfter=4*mm)
    name_style = ParagraphStyle("Name", parent=styles["Normal"], fontSize=22, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=4*mm, spaceBefore=4*mm)
    score_style = ParagraphStyle("Score", parent=styles["Normal"], fontSize=18, textColor=GREEN, alignment=TA_CENTER, spaceAfter=6*mm)

    elements = []

    elements.append(Spacer(1, 20*mm))
    elements.append(Paragraph("🏥", ParagraphStyle("Emoji", parent=styles["Normal"], fontSize=40, alignment=TA_CENTER)))
    elements.append(Paragraph("PédiaOnco", title_style))
    elements.append(Paragraph("CERTIFICAT DE RÉUSSITE", ParagraphStyle("CertLabel", parent=styles["Normal"], fontSize=14, textColor=ACCENT, alignment=TA_CENTER, spaceAfter=10*mm)))
    elements.append(Spacer(1, 8*mm))

    elements.append(Paragraph("Ce certificat est décerné à", body_style))
    elements.append(Paragraph(student_name, name_style))
    elements.append(Paragraph("pour avoir complété le programme d'apprentissage en", body_style))
    elements.append(Paragraph("Soins Pédiatriques en Oncologie", ParagraphStyle("Prog", parent=styles["Normal"], fontSize=14, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=6*mm)))

    modules_done = [p["module_name"] for p in modules_progress if p["completed"]]
    if modules_done:
        mods_text = " • ".join(modules_done)
        elements.append(Paragraph(f"Modules validés : {mods_text}", ParagraphStyle("Mods", parent=styles["Normal"], fontSize=11, textColor=HexColor("#555555"), alignment=TA_CENTER, spaceAfter=6*mm)))

    elements.append(Paragraph(f"Score moyen : {avg_score}%", score_style))
    elements.append(Spacer(1, 6*mm))

    elements.append(Paragraph("Félicitations pour votre engagement et votre réussite !", body_style))
    elements.append(Spacer(1, 10*mm))

    if HAVE_QR:
        qr_data = f"PédiaOnco-CERT:{student_name}:{avg_score}:{datetime.now().strftime('%Y%m%d')}"
        qr_img = qrcode.make(qr_data)
        qr_buf = BytesIO()
        qr_img.save(qr_buf, format="PNG")
        qr_buf.seek(0)
        elements.append(RLImage(qr_buf, width=60*mm, height=60*mm))
        elements.append(Spacer(1, 4*mm))

    elements.append(Paragraph(f"Fait le {datetime.now().strftime('%d %B %Y')}", ParagraphStyle("Date", parent=styles["Normal"], fontSize=10, textColor=HexColor("#999999"), alignment=TA_CENTER, spaceAfter=4*mm)))
    elements.append(Paragraph("Pr TARRAD Mohammed", ParagraphStyle("Sign", parent=styles["Normal"], fontSize=12, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=2*mm)))
    elements.append(Paragraph("Professeur de Pédiatrie Oncologique", ParagraphStyle("TitleSign", parent=styles["Normal"], fontSize=9, textColor=HexColor("#777777"), alignment=TA_CENTER)))

    elements.append(Spacer(1, 10*mm))
    elements.append(Paragraph(
        "Ce certificat est généré automatiquement par PédiaOnco.<br/>"
        "Vérifiable via QR code.",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8, textColor=HexColor("#AAAAAA"), alignment=TA_CENTER)
    ))

    doc.build(elements)
    return output_path
