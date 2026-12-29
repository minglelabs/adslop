"""The twelfth map, the garden with the hedges: its cannon (export.py finds it through props.MODELS). The paving, the railings, the leaves and the hedges are in hedge.py.
Lengths are the game's; everything stands on y 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from fork import named
def rollgun():
    """a dark round-bellied barrel with two light blue rings at its mouth and one round the knob behind, on a wooden carriage whose four little wheels roll sideways. 0.95 long, 0.84 wide; it points away from the player and a little up"""
    root = named('root'); FE = mat('iron', '#5d5d62', .30, .25, .5, coat=.45); BL = mat('ring', '#5fb2f8', .35, 0, .5, coat=.5); DK = mat('neck', '#474b62', .3, .3, .5, coat=.5); KN = mat('knob', '#5b5e68', .42, .3, .5); BO = mat('bore', '#1b2338', .8)
    W = mat('wood', '#b98a5c', .6, 0, .4, coat=.08); W2 = mat('cheek', '#a2734a', .62, 0, .4, coat=.06); WH = mat('wheel', '#c4986a', .58, 0, .4, coat=.1); HB = mat('strap', '#c09263', .58, 0, .4, coat=.1); HU = mat('hub', '#45464c', .4, .35, .5)
    g = named('gun', root); place(g, T(0, .395, .0)@R('x', -78)@S(1, 1.05, 1))
    lathe([(0, -.440), (.140, -.438), (.176, -.418), (.204, -.36), (.223, -.27), (.231, -.16), (.226, -.04), (.211, .08), (.191, .20), (.174, .305)], FE, g, None, 44, 60)
    torus(.176, .019, BL, g, T(0, .318, 0), 44, 12)
    lathe([(.164, .30), (.166, .345), (.171, .39), (.175, .430)], DK, g, None, 40, 60); torus(.166, .023, BL, g, T(0, .440, 0), 44, 12); lathe([(.150, .440), (.138, .26), (0, .26)], BO, g, None, 24, 45)
    # behind: a flat blue ring round a dark knob
    lathe([(.150, -.430), (.152, -.452), (.143, -.466), (.120, -.472), (.096, -.468), (.082, -.452), (.080, -.430)], BL, g, None, 44, 60); lathe([(.088, -.440), (.074, -.470), (.058, -.492), (.030, -.500), (0, -.500)], KN, g, None, 11, 12)
    for k in (1, -1):
        slab([(-.33, .10), (.30, .10), (.30, .18), (.20, .22), (.17, .33), (.07, .385), (-.09, .385), (-.21, .31), (-.33, .22)], .070, W2, root, T(k*.262, 0, 0)@R('y', 90), .018, 3)
        box(.075, .105, .60, W, root, T(k*.338, .150, 0), .018, 2); box(.092, .150, .085, HB, root, T(k*.340, .168, -.03), .016, 2)
        for z in (-.33, .33):
            c = T(k*.318, .124, z)@R('x', 90)
            lathe([(0, -.048), (.104, -.048), (.119, -.036), (.124, -.015), (.124, .015), (.119, .036), (.104, .048), (.066, .050), (.060, .040), (0, .040)], WH, root, c, 36, 50); lathe([(0, .056), (.036, .056), (.052, .048), (.054, .034)], HU, root, c, 24, 50); lathe([(0, -.056), (.036, -.056), (.052, -.050), (.054, -.040)], HU, root, c, 24, 50)
    for z in (-.27, .285): box(.56, .072, .085, W, root, T(0, .135, z), .018, 2)
    box(.40, .06, .34, W2, root, T(0, .135, 0), .015, 2); return root
MODELS = dict(rollgun=rollgun)
