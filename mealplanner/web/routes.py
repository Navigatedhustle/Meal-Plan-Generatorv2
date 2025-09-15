import os, io, datetime
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple
from flask import Blueprint, render_template, request, send_file, make_response

from mealplanner.services.meals_loader import load_meals
from mealplanner.services.macros import grams_from_kcal
from mealplanner.services.planner import filter_meals, pick_day_plan, aggregate_grocery_list

bp = Blueprint("web", __name__, template_folder="../templates", static_folder="../static", url_prefix="/")

APP_NAME = "Home Meal Planner"

ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "very": 1.725,
    "athlete": 1.9,
}

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors
    REPORTLAB = True
except Exception:
    REPORTLAB = False

def mifflin_st_jeor(sex: str, age: int, height_cm: float, weight_kg: float) -> float:
    if sex.lower() == "male":
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

def compute_tdee(bmr: float, activity: str) -> float:
    return bmr * ACTIVITY_FACTORS.get(activity, 1.2)

@dataclass
class Result:
    token: str
    tdee: int
    target_kcal: int
    days: int
    meals_per_day: int
    p_g: int
    c_g: int
    f_g: int
    plan: List[List[Dict[str,Any]]]
    day_totals: List[int]
    grocery: Dict[str,int]

_RESULTS: Dict[str, Dict[str, Any]] = {}

@bp.get("/")
def index():
    return render_template("index.html", app_name=APP_NAME, activities=ACTIVITY_FACTORS, result=None, year=datetime.datetime.now().year)

@bp.post("/generate")
def generate():
    form = request.form
    tdee_raw = (form.get("tdee") or "").strip()
    activity = form.get("activity", "sedentary")

    if tdee_raw:
        try:
            tdee = int(float(tdee_raw))
        except Exception:
            tdee = 0
    else:
        sex = form.get("sex","male")
        def _f(x, default=None):
            try: return float(x)
            except Exception: return default
        try:
            age = int(form.get("age","30"))
        except Exception:
            age = 30
        ft = _f(form.get("height_ft"), None)
        inch = _f(form.get("height_in"), None)
        lb = _f(form.get("weight_lb"), None)
        height_cm = ( (ft or 0)*12 + (inch or 0) ) * 2.54 if (ft is not None or inch is not None) else _f(form.get("height_cm"), 175.0)
        weight_kg = (lb * 0.45359237) if (lb is not None) else _f(form.get("weight_kg"), 80.0)
        bmr = mifflin_st_jeor(sex, age, height_cm, weight_kg)
        tdee = int(round(compute_tdee(bmr, activity)))

    days = max(1, min(7, int(form.get("days","3"))))
    meals_per_day = max(2, min(5, int(form.get("meals_per_day","3"))))

    prefs = {
        "vegetarian": bool(form.get("vegetarian")),
        "vegan": bool(form.get("vegan")),
        "dairy_free": bool(form.get("dairy_free")),
        "gluten_free": bool(form.get("gluten_free")),
        "excludes": form.get("excludes",""),
    }

    target_kcal = int(round(tdee * 0.75))
    p_g, c_g, f_g = grams_from_kcal(target_kcal)

    meals = filter_meals(load_meals(), prefs)

    plan: List[List[Dict[str,Any]]] = []
    totals: List[int] = []
    for _ in range(days):
        picks, total = pick_day_plan(target_kcal, meals, meals_per_day, macro_targets=(p_g, c_g, f_g))
        plan.append(picks)
        totals.append(total)

    grocery = aggregate_grocery_list(plan)

    token = os.urandom(6).hex()
    _RESULTS[token] = {
        "tdee": tdee, "target_kcal": target_kcal, "days": days, "meals_per_day": meals_per_day,
        "p_g": p_g, "c_g": c_g, "f_g": f_g, "plan": plan, "day_totals": totals, "grocery": grocery
    }

    result = Result(token, tdee, target_kcal, days, meals_per_day, p_g, c_g, f_g, plan, totals, grocery)
    return render_template("index.html", app_name=APP_NAME, activities=ACTIVITY_FACTORS, result=result, year=datetime.datetime.now().year)

@bp.get("/pdf/<token>")
def pdf(token: str):
    data = _RESULTS.get(token)
    if not data:
        return make_response("Session expired. Please regenerate.", 410)
    if not REPORTLAB:
        return make_response("PDF engine not installed. Run: pip install reportlab", 501)

    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, title=f"{APP_NAME} Plan")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Small', fontSize=9, leading=11))
    story: List[Any] = []

    story.append(Paragraph(f"<b>{APP_NAME}</b>", styles['Title']))
    story.append(Paragraph(f"Target: {data['target_kcal']} kcal/day • Days: {data['days']} • Meals/day: {data['meals_per_day']}", styles['Normal']))
    story.append(Paragraph(f"Macros/day: {data['p_g']}P / {data['c_g']}C / {data['f_g']}F (g)", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    for i, day in enumerate(data['plan'], start=1):
        story.append(Paragraph(f"<b>Day {i}</b> (~{data['day_totals'][i-1]} kcal)", styles['Heading2']))
        table_data = [["Meal","kcal","P","C","F"]]
        for m in day:
            table_data.append([m['name'], str(m['K']), str(m['P']), str(m['C']), str(m['F'])])
        t = Table(table_data, hAlign='LEFT', colWidths=[3.7*inch, 0.8*inch, 0.6*inch, 0.6*inch, 0.6*inch])
        t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey), ('BACKGROUND',(0,0),(-1,0),colors.lightgrey), ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold')]))
        story.append(t)
        for m in day:
            steps = m.get('instructions') or []
            if steps:
                story.append(Paragraph(f"<b>Steps – {m['name']}</b>", styles['Normal']))
                story.append(Paragraph("<br/>".join([f"{idx+1}. {s}" for idx, s in enumerate(steps)]), styles['Small']))
        story.append(Spacer(1, 0.2*inch))

    story.append(PageBreak())
    story.append(Paragraph("<b>Grocery List</b>", styles['Heading2']))
    glines = [f"• {item}  x{qty}" for item, qty in data['grocery'].items()]
    story.append(Paragraph("<br/>".join(glines), styles['Small']))

    doc.build(story)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name=f"meal_plan_{token}.pdf", mimetype='application/pdf')
