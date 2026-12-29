"""Every open choice of the rebuild, with its place in the paper (Li, Liang, Peng and Yin, 2024)."""

# Offers of the AI-assisted job (Section 3.2, page 4): x drawn from this set; wage premium dw = x - 3.
OFFERS = [1.5, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75, 4, 4.5]
FIXED_PAY = 3.0

# Participants per treatment after the attention checks (Section 4, page 6).
N_TREATMENT = {"ai_primary": 196, "human_primary": 183}

# Cell sizes are not printed. Choice: equal cells (x "randomly sampled from the set", read as uniform).
EQUAL_CELLS = True

# Figure 1a: page 6 (index 5), first raster image. Marker colors and tolerance.
FIG_PAGE_INDEX = 5
FIG_IMAGE_ORDER = 0
COLORS = {"ai_primary": (33, 85, 205), "human_primary": (253, 141, 20)}
GRID_COLOR = (189, 189, 189)
COLOR_TOL = 60
WHITE_PENALTY = 2.0
SIDE_SHIFT = 2  # pixels sideways allowed when sliding a template
# A clean marker of each series, used as template: (series, dw).
TEMPLATE_CELL = {"ai_primary": -1.5, "human_primary": 0.75}
# A cell whose best score is under this share of the template is taken as hidden.
HIDDEN_SHARE = 0.5
# Value given to a hidden cell, and whether to keep it (frozen note: blue at dw=+1.5 hidden under the orange square at 1.0).
HIDDEN_VALUE = 1.0
DROP_HIDDEN = False
