import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pebbles import *
out, scale, js = args()[0], float(args()[1]), args()[2]
s = reset(64); M, a = build(); pile(js, shapes()); camera(CX, CY, 650, 813, DIST, 2.2154*scale); render(out)
