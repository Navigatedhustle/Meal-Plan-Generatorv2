import random
from typing import List, Dict, Any, Tuple, Optional

MEAL_TYPES = ["breakfast","lunch","dinner","snack"]

def filter_meals(meals: List[Dict[str,Any]], prefs: Dict[str,Any]) -> List[Dict[str,Any]]:
    sel = []
    excludes = set([x.strip().lower() for x in (prefs.get("excludes","") or "").split(',') if x.strip()])
    for m in meals:
        tags = set(m.get("tags", []))
        if prefs.get("vegetarian") and not ("vegetarian" in tags or "vegan" in tags):
            continue
        if prefs.get("vegan") and "vegan" not in tags:
            continue
        if prefs.get("dairy_free") and "dairy_free" not in tags and "vegan" not in tags:
            continue
        if excludes:
            blob = (m.get("name","") + " " + " ".join(m.get("ingredients",[]))).lower()
            if any(x in blob for x in excludes):
                continue
        sel.append(m)
    return sel or meals[:]  # fallback

def _score_plan(picks, kcal_target, p_t, c_t, f_t):
    k = sum(m["K"] for m in picks)
    p = sum(m["P"] for m in picks)
    c = sum(m["C"] for m in picks)
    f = sum(m["F"] for m in picks)
    return abs(k - kcal_target) * 1.0 + abs(p - p_t) * 2.0 + abs(c - c_t) * 1.5 + abs(f - f_t) * 1.5

def pick_day_plan(target_kcal: int, meals_db: List[Dict[str,Any]], meals_per_day: int,
                  macro_targets: Optional[Tuple[int,int,int]] = None) -> Tuple[List[Dict[str,Any]], int]:
    by_type = {mt: [m for m in meals_db if m.get("meal_type") == mt] for mt in MEAL_TYPES}
    seq = []
    if meals_per_day >= 3:
        seq = ["breakfast","lunch","dinner"]
        remain = meals_per_day - 3
    else:
        seq = ["lunch","dinner"][:meals_per_day]
        remain = 0
    for _ in range(remain):
        seq.append("snack")
    random.shuffle(seq)

    picks: List[Dict[str,Any]] = []
    total_k = 0
    for mt in seq:
        bucket = by_type.get(mt) or meals_db
        choice = random.choice(bucket)
        picks.append(choice)
        total_k += choice["K"]

    attempts = 150
    lower, upper = int(target_kcal * 0.95), int(target_kcal * 1.05)
    if macro_targets:
        p_t, c_t, f_t = macro_targets
        best_score = _score_plan(picks, target_kcal, p_t, c_t, f_t)
    else:
        best_score = abs(total_k - target_kcal)

    while attempts > 0:
        attempts -= 1
        idx = random.randrange(0, len(picks))
        mt = picks[idx]["meal_type"]
        bucket = by_type.get(mt) or meals_db
        cand = random.choice(bucket)
        new_picks = picks[:]
        new_picks[idx] = cand

        if macro_targets:
            sc = _score_plan(new_picks, target_kcal, p_t, c_t, f_t)
            if sc < best_score:
                picks = new_picks
                best_score = sc
                total_k = sum(m["K"] for m in picks)
        else:
            new_total = total_k - picks[idx]["K"] + cand["K"]
            if abs(new_total - target_kcal) < abs(total_k - target_kcal):
                picks[idx] = cand
                total_k = new_total

        if lower <= total_k <= upper and (not macro_targets or best_score < 20):
            break

    return picks, total_k

def aggregate_grocery_list(plan: List[List[Dict[str,Any]]]) -> Dict[str,int]:
    counts = {}
    for day in plan:
        for meal in day:
            for item in meal.get("ingredients", []):
                counts[item] = counts.get(item, 0) + 1
    return counts
