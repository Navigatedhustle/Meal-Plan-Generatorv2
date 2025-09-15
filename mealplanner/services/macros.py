KCAL_PER_G_PROTEIN = 4
KCAL_PER_G_CARB = 4
KCAL_PER_G_FAT = 9

def grams_from_kcal(target_kcal: float, p_ratio: float = 0.40, c_ratio: float = 0.30, f_ratio: float = 0.30):
    p_g = round((target_kcal * p_ratio) / KCAL_PER_G_PROTEIN)
    c_g = round((target_kcal * c_ratio) / KCAL_PER_G_CARB)
    f_g = round((target_kcal * f_ratio) / KCAL_PER_G_FAT)
    return p_g, c_g, f_g
