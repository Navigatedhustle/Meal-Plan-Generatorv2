import json, os
from typing import List, Dict, Any

ASSET_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "meals.json")

def load_meals() -> List[Dict[str, Any]]:
    if os.path.exists(ASSET_PATH):
        with open(ASSET_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return default_meals()

def default_meals() -> List[Dict[str, Any]]:
    return [
        {"name":"Greek Yogurt Parfait","meal_type":"breakfast","K":320,"P":28,"C":38,"F":6,
         "tags":["breakfast","quick","high_protein"],
         "ingredients":["2 cups 0% Greek yogurt","1/2 cup berries","1/4 cup granola","1 tbsp honey"],
         "instructions":["Add half the yogurt to a bowl.","Layer berries and granola.","Top with remaining yogurt and drizzle honey."]},
        {"name":"Protein Oats","meal_type":"breakfast","K":400,"P":30,"C":50,"F":9,
         "tags":["breakfast","high_protein","quick"],
         "ingredients":["1/2 cup oats","1 scoop whey","1 cup almond milk","1 banana"],
         "instructions":["Microwave oats with milk 2 min.","Stir in protein powder.","Slice banana on top."]},
        {"name":"Chicken Burrito Bowl","meal_type":"lunch","K":520,"P":45,"C":58,"F":12,
         "tags":["lunch","high_protein","quick"],
         "ingredients":["6 oz chicken","3/4 cup brown rice","1/2 cup black beans","pico","lettuce"],
         "instructions":["Warm rice and beans.","Top with sliced cooked chicken, pico and lettuce."]},
        {"name":"Chickpea Salad Bowl","meal_type":"lunch","K":450,"P":20,"C":55,"F":14,
         "tags":["lunch","vegetarian","budget"],
         "ingredients":["1 cup chickpeas","mixed greens","cucumber","tomato","light vinaigrette"],
         "instructions":["Rinse chickpeas.","Toss all ingredients with dressing."]},
        {"name":"Salmon, Quinoa, Broccoli","meal_type":"dinner","K":560,"P":42,"C":50,"F":18,
         "tags":["dinner","high_protein"],
         "ingredients":["6 oz salmon","3/4 cup quinoa","1.5 cups broccoli","lemon","olive oil"],
         "instructions":["Bake salmon 10–12 min at 400°F (200°C).","Microwave or steam broccoli.","Serve with cooked quinoa and lemon."]},
        {"name":"Tofu Stir-Fry + Rice","meal_type":"dinner","K":520,"P":28,"C":62,"F":16,
         "tags":["dinner","vegan","dairy_free","quick"],
         "ingredients":["6 oz tofu","mixed veg","1 tbsp soy sauce","3/4 cup rice"],
         "instructions":["Stir-fry tofu and veg 6–8 min.","Add soy sauce; serve over rice."]},
        {"name":"Protein Shake","meal_type":"snack","K":180,"P":24,"C":6,"F":5,
         "tags":["snack","high_protein","quick"],
         "ingredients":["1 scoop whey","water or milk"],
         "instructions":["Shake or blend until smooth."]},
        {"name":"Apple + Peanut Butter","meal_type":"snack","K":240,"P":7,"C":28,"F":12,
         "tags":["snack","budget","quick"],
         "ingredients":["1 apple","1.5 tbsp peanut butter"],
         "instructions":["Slice apple and dip in peanut butter."]},
    ]
