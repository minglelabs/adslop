"""The things of the watchtower road: the little blue cannon, the three towers (planks, stone, storm), the archer, the great crossbow, posts of the gate and of the boards, an arrow. Lengths are the game's; everything stands on y 0.
export.py and test_watch.py find them through props.MODELS. The colours are measured on the ad's frames."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def named(name, parent=None, M=None):
    b = bone(name, parent)
    if M is not None: place(b, M)
    return b
def snub():
    """the cannon: a fat blue bottle of a barrel that points up and away from the player, a gray ring with a button on its back plate, a deep blue cart on two rows of three wheels whose hubs face the player (it only ever rolls sideways)"""
    root = named('root'); B = mat('body', '#1f86ea', .34, 0, .5, coat=.55); L = mat('light', '#57b8fb', .28, 0, .5, coat=.7); D = mat('deep', '#1238b0', .45, 0, .5, coat=.35); P = mat('pale', '#c4cfdd', .42, .1, .5); K = mat('tyre', '#1b171b', .62, 0, .35); H = mat('hub', '#e2dedb', .38, .1, .5); G = mat('ring', '#a9b6c3', .36, .25, .5); IN = mat('bore', '#0b2a74', .8)
    box(.40, .085, .47, D, root, T(0, .128, -.005), .026, 3); box(.33, .07, .36, B, root, T(0, .185, -.01), .024, 3)
    for k in (1, -1): slab([(-.17, 0), (.20, 0), (.205, .10), (.13, .17), (-.02, .19), (-.15, .12)], .060, D, root, T(k*.165, .150, 0)@R('y', 90), .020, 3); limb((k*.085, .305, .165), (k*.172, .175, .185), .034, .030, D, root, None, 10)
    g = named('gun', root, T(0, .262, .045)@R('x', -47))                                              # y = along the barrel, away from the player and up
    lathe([(0, -.158), (.052, -.154), (.105, -.134), (.150, -.092), (.176, -.030), (.182, .035), (.172, .100), (.148, .160), (.127, .215), (.116, .262), (.112, .295)], B, g, None, 34, 60, 'barrel')
    lathe([(.110, .285), (.119, .291), (.125, .306), (.126, .344), (.121, .362), (.108, .370), (.092, .366), (.086, .352)], L, g, None, 34, 50, 'lip'); lathe([(.087, .356), (.083, .20), (0, .19)], IN, g, None, 24, 40, 'bore'); torus(.146, .011, L, g, T(0, .165, 0), 34, 8)
    slab([(-.030, .045), (.030, .045), (.023, .285), (-.023, .285)], .014, P, g, T(0, 0, .197)@R('x', -16.5), .006, 2); box(.044, .050, .034, G, g, T(0, .085, .184)@R('x', -14), .010, 2)      # the pale strip along its back, and the sight on it
    q = named('back', root, T(0, .312, .178)@R('x', 66)); lathe([(0, -.03), (.112, -.03), (.116, .0), (.104, .018), (0, .018)], B, q, None, 28, 40); torus(.074, .0185, G, q, T(0, .020, 0), 28, 10); ball(1, L, q, T(0, .018, 0)@S(.046, .030, .046), 18)
    for a in (45, 135, 225, 315): box(.030, .020, .034, P, q, R('y', a)@T(0, .018, .108), .006, 1)
    for z in (.205, -.215):
        for x in (-.170, 0, .170):
            w = T(x, .066, z)@R('x', 90 if z > 0 else -90); h = .036; lathe([(.030, -h), (.052, -h), (.064, -h*.55), (.066, 0), (.064, h*.55), (.052, h), (.040, h), (.038, h*.6)], K, root, w, 22, 50, 'tyre'); lathe([(0, h*.95), (.018, h*.93), (.034, h*.72), (.041, h*.5), (0, h*.4)], H, root, w, 18, 60, 'hub')
        limb((-.16, .066, z*.86), (.16, .066, z*.86), .020, .020, D, root, None, 8)
    return root
def perch():
    """the first tower: four splayed legs, crossed planks between them, a floor whose boards stick out in front, a low box round the archer that is open towards the player. Its own middle is at x 0, z 0; the front feet stand at z +.45"""
    root = named('root'); W = mat('wood', '#c4691f', .62, 0, .35); W2 = mat('plank', '#b45a1a', .66, 0, .3); W3 = mat('edge', '#d98a3a', .58, 0, .35); DK = mat('shade', '#8e4414', .7, 0, .3); r = rng(5)
    B = lambda w, h, d, M, m=W, bev=.014: box(w, h, d, m, root, M, bev, 2)
    def beam(a, b, w, t, m, face=None):
        """a plank from a to b, w wide and t thick, its broad side towards `face`"""
        a, b = np.array(a, float), np.array(b, float); y = (b-a)/np.linalg.norm(b-a); z = np.array(face or (0, 0, 1.), float); x = np.cross(y, z); x /= np.linalg.norm(x); z = np.cross(x, y); M = Matrix((( x[0], y[0], z[0], 0), (x[1], y[1], z[1], 0), (x[2], y[2], z[2], 0), (0, 0, 0, 1))); return box(w, np.linalg.norm(b-a), t, m, root, T(*((a+b)/2))@M, .013, 2)
    # the legs: broad at the foot, narrower on top
    for kx in (1, -1):
        for kz in (1, -1):
            fx, fz, tx, tz = kx*.482, kz*.345, kx*.408, kz*.300; a, b = .112, .078; v = [(fx+sx*a, 0, fz+sz*.095) for sx in (-1, 1) for sz in (-1, 1)]+[(tx+sx*b, 1.20, tz+sz*.075) for sx in (-1, 1) for sz in (-1, 1)]; bevel(mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], W, root), .016, 2)
    for kz in (1, -1): z = kz*.345; beam((-.47, .545, z), (.47, .545, z), .205, .085, W if kz > 0 else DK); beam((-.42, 1.10, kz*.312), (.42, 1.10, kz*.312), .10, .08, DK)
    for kx in (1, -1): x = kx*.462; beam((x, .545, -.33), (x, .545, .33), .19, .075, W2 if kx < 0 else DK, (1, 0, 0)); beam((kx*.415, 1.10, -.29), (kx*.415, 1.10, .29), .10, .07, DK, (1, 0, 0))
    beam((-.365, 1.055, .340), (.385, .700, .358), .150, .055, W); beam((.375, 1.075, .285), (-.375, .665, .300), .125, .05, W2)                               # crossed planks in front
    beam((.365, 1.055, -.32), (-.385, .690, -.33), .13, .05, DK); beam((-.375, 1.075, -.28), (.375, .665, -.29), .12, .05, W2)
    for kx in (1, -1): beam((kx*.440, .690, .27), (kx*.418, 1.05, -.26), .12, .05, W2, (1, 0, 0)); beam((kx*.425, .690, -.27), (kx*.405, 1.05, .25), .11, .045, DK, (1, 0, 0))
    # the floor: a dark frame, then boards whose ends hang over the front and the back in uneven lengths
    B(.98, .07, .84, T(0, 1.19, 0), DK)
    for i, w in enumerate((.225, .195, .215, .180, .215)):
        x = -.515+sum((.225, .195, .215, .180, .215)[:i])+w/2+i*.002; d = r.uniform(-.012, .016)
        for kz in (1, -1): M = T(x, 1.262+r.uniform(-.006, .008), kz*(.438+d))@R('y', r.uniform(-1.5, 1.5))@R('x', kz*7); B(w-.010, .135+r.uniform(-.012, .012), .070, M, W if (i+(kz > 0)) % 2 else W2, .016)
        B(w-.006, .05, .84, T(x, 1.316, 0), W2 if i % 2 else W, .010)
    for i in range(4):
        for kx in (1, -1): B(.070, .13+r.uniform(-.01, .01), .200, T(kx*(.522+r.uniform(-.008, .010)), 1.262, -.315+i*.210)@R('z', -kx*7), W if (i+(kx > 0)) % 2 else W2, .016)
    # the box: two corner posts at the back and one broad board on each side but the front, with a paler edge on top
    for kx in (1, -1): B(.090, .335, .090, T(kx*.455, 1.480, -.365), W, .016); B(.100, .026, .100, T(kx*.455, 1.655, -.365), W3, .008)
    B(.83, .150, .050, T(0, 1.425, -.372), W, .012); B(.83, .022, .060, T(0, 1.506, -.372), W3, .007)
    for kx in (1, -1): B(.050, .150, .66, T(kx*.462, 1.425, 0), W2, .012); B(.060, .022, .66, T(kx*.462, 1.506, 0), W3, .007)
    return root
def marksman():
    """the archer on the towers, 1.15 high: a blue tunic with short sleeves, a leather pack with a white star on his back, brown gloves, a gray skirt with blue panels, a round blue helmet with a pale brow. He looks towards +z.
    bones: hip, chest, head, arml > forel > bow, armr > forer > shaft"""
    root = named('root'); A = mat('tunic', '#2b83ea', .52, 0, .35, coat=.15); L = mat('light', '#7cc4f6', .40, 0, .45, coat=.3); D = mat('skirt', '#4a4c55', .7); PN = mat('panel', '#1c62d8', .55, 0, .3); K = mat('skin', '#d9a184', .6); GV = mat('glove', '#8a4a34', .65); HB = mat('helmet', '#4fa8ea', .30, .12, .6, coat=.5); RM = mat('brow', '#d8ecf8', .34, .1, .5, coat=.3); LE = mat('pack', '#c49a80', .6); ST = mat('strap', '#7a5444', .65); W = mat('star', '#f4f4f0', .45); BO = mat('boot', '#7c4a34', .7); BW = mat('bow', '#9aa0a8', .36, .45, .5); SG = mat('string', '#e8ecf0', .5); SH = mat('shaft', '#8f8a86', .5); HD = mat('head', '#eef0f4', .35, .15, .5)
    hip = named('hip', root, T(0, .47, 0))
    lathe([(0, .10), (.098, .10), (.112, .06), (.128, 0), (.150, -.09), (.176, -.19), (.184, -.225), (.170, -.228), (.12, -.10), (0, -.02)], D, hip, S(1, 1, .86), 40, 50, wave=lambda a, t, r: r*(1+.045*math.sin(a*8)*(t > .4)*(t < .85)))
    for a in (0, 90, 180, 270): v = []; [v.extend([(math.sin(math.radians(a+q))*(rr+.010), y, math.cos(math.radians(a+q))*(rr+.010)*.86) for q in (-17-j*1.2, 0, 17+j*1.2)]) for j, (rr, y) in enumerate(((.112, .065), (.130, 0), (.152, -.09), (.178, -.185), (.186, -.215)))]; solid(mesh(v, [(i*3+j, i*3+j+1, i*3+j+4, i*3+j+3) for i in range(4) for j in range(2)], PN, hip, None, 60), .012, 1)
    lathe([(.112, .045), (.124, .050), (.126, .085), (.112, .092)], ST, hip, S(1, 1, .88), 32, 50); box(.050, .044, .020, W, hip, T(0, .068, .108), .006, 2)
    for k in (1, -1): limb((k*.070, -.10, 0), (k*.082, -.36, .005), .056, .048, BO, hip, None, 14); limb((k*.082, -.425, -.012), (k*.092, -.430, .082), .046, .042, BO, hip, None, 14); lathe([(.050, -.012), (.060, -.008), (.060, .014), (.050, .018)], LE, hip, T(k*.080, -.300, .004), 20, 50)
    ch = named('chest', hip, T(0, .10, 0)); lathe([(0, .292), (.050, .290), (.098, .272), (.130, .225), (.140, .165), (.128, .085), (.110, .015), (.104, -.02), (0, -.02)], A, ch, S(1.10, 1, .82), 32, 60)
    lathe([(.060, .270), (.088, .272), (.092, .295), (.070, .310), (.055, .305)], L, ch, S(1.05, 1, .92), 26, 50); tube([(-.125, .245, .055), (-.04, .165, .112), (.05, .070, .100), (.112, .000, .055)], .0145, ST, ch, None, 8, 1.8)
    bevel(box(.150, .220, .085, LE, ch, T(-.012, .150, -.142)@R('z', 7)), .024, 3); box(.158, .040, .092, ST, ch, T(-.012, .218, -.142)@R('z', 7), .012, 2); slab([(0, .038), (.030, 0), (0, -.038), (-.030, 0)], .014, W, ch, T(-.014, .140, -.190)@R('z', 7), .004, 1)      # the pack and its star
    for x in (-.045, 0, .04): cyl(.010, .010, .13, SH, ch, T(x-.02, .24, -.135)@R('z', 8+x*60), 8); mesh([(-.014, 0, 0), (.014, 0, 0), (.014, .05, 0), (-.014, .05, 0)], [(0, 1, 2, 3)], W, ch, T(x-.038, .345, -.135)@R('z', 8))
    h = named('head', ch, T(0, .305, .008)); limb((0, -.03, 0), (0, .05, .004), .046, .046, K, h, None, 14); ball(1, K, h, T(0, .100, .016)@S(.092, .098, .092), 22); ball(.020, K, h, T(0, .080, .108), 10)
    for k in (1, -1): ball(1, D, h, T(k*.034, .100, .101)@S(.012, .016, .008), 10)
    lathe([(0, .128), (.040, .123), (.080, .100), (.108, .062), (.122, .014), (.122, -.020), (.112, -.022)], HB, h, T(0, .112, -.004)@R('x', -9), 34, 60); lathe([(.118, -.026), (.133, -.022), (.137, .0), (.130, .018), (.116, .020)], RM, h, T(0, .112, -.004)@R('x', -9), 34, 50)
    lathe([(.120, -.012), (.124, -.075), (.115, -.110), (.106, -.108), (.110, -.03)], HB, h, T(0, .112, -.004)@R('y', 180), 28, 60, sweep=205); tube([(0, .100, .122), (0, .190, .075), (0, .238, -.01), (0, .205, -.09), (0, .110, -.128)], .014, RM, h, None, 8, 1.3); ball(.024, W, h, T(0, .132, .136), 12)
    for n, k in (('l', 1), ('r', -1)):
        a = named('arm'+n, ch, T(k*.150, .222, 0)); lathe([(0, .068), (.040, .062), (.070, .036), (.080, 0), (.074, -.040), (.060, -.080), (.045, -.082)], A, a, None, 24, 60); torus(.064, .010, L, a, T(0, -.078, 0), 22, 7); limb((0, -.06, 0), (0, -.145, 0), .044, .040, K, a, None, 14)
        f = named('fore'+n, a, T(0, -.150, 0)); limb((0, .01, 0), (0, -.115, 0), .043, .036, GV, f, None, 14); lathe([(.040, .012), (.054, .008), (.056, -.030), (.043, -.036)], LE, f, None, 20, 50); ball(1, GV, f, T(0, -.150, .002)@S(.044, .050, .040), 16)
    b = named('bow', s_ := bpy.data.objects['forel'], T(0, -.155, .035)); p = [(0, .315, -.095), (0, .285, -.055), (0, .215, .010), (0, .110, .046), (0, 0, .050), (0, -.110, .046), (0, -.215, .010), (0, -.285, -.055), (0, -.315, -.095)]; tube(p, [.007, .013, .018, .021, .019, .021, .018, .013, .007], BW, b, None, 10, 1.5); limb((0, .045, .049), (0, -.045, .049), .024, .024, GV, b, None, 10)
    for y in (.120, -.120): torus(.021, .007, W, b, T(0, y, .043), 14, 6)
    s = named('string', b)                                                                         # the string is drawn by the game from the tips to the hand
    a = named('shaft', bpy.data.objects['forer'], T(0, -.160, .0)); arrow(a, SH, HD, W, .62); return root
def arrow(par, SH, HD, FL, l, M=Matrix()):
    """an arrow lying along +z from its nock at the origin: a broad pale head, two feathers"""
    limb((0, 0, 0), (0, 0, l*.86), .0125, .0125, SH, par, M, 8); q = M@T(0, 0, l*.80)@R('x', 90); mesh([(-.058, 0, 0), (0, .018, .020), (.058, 0, 0), (0, .018, -.020), (0, l*.27, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], HD, par, q)
    for a in (0, 90): mesh([(-.034, .0, 0), (.034, .0, 0), (.034, .085, 0), (0, .115, 0), (-.034, .085, 0)], [(0, 1, 2, 3, 4)], FL, par, M@R('z', a)@R('x', 90))
def shaft():
    """one arrow on its own, 1 long, along -z, its middle at the origin"""
    root = named('root'); arrow(root, mat('shaft', '#e8b04a', .5), mat('head', '#f6f4ec', .35, .1, .5), mat('feather', '#f0f4fa', .5), 1., T(0, 0, .5)@R('y', 180)); return root
def fort(root, C, w=1.46, d=1.22):
    """what the two stone towers share: walls with an arch in front that one can look into, feet, a trim round the arch, a band with rivets, a pennant, four corner battlements. C: materials wall, trim, band, rivet, flag, hem, top, dark"""
    B = lambda a, b, c, M, m, bev=.022: box(a, b, c, m, root, M, bev, 3); zf = d/2; a, y0 = .385, .44; n = 14; arc = [(a*math.cos(math.pi*i/n), y0+a*math.sin(math.pi*i/n)) for i in range(n+1)]
    slab([(-w/2, 0), (-a, 0)]+arc[::-1]+[(a, 0), (w/2, 0), (w/2, 1.44), (-w/2, 1.44)], .17, C['wall'], root, T(0, 0, zf-.085), .020, 2)
    for k in (1, -1): B(.17, 1.44, d-.02, T(k*(w/2-.085), .72, 0), C['wall'])
    B(w-.02, 1.44, .17, T(0, .72, -zf+.085), C['wall']); box(w-.30, .02, d-.30, C['dark'], root, T(0, 1.42, 0)); box(w-.32, 1.40, .02, C['dark'], root, T(0, .70, -zf+.19)); [box(.02, 1.40, d-.34, C['dark'], root, T(k*(w/2-.18), .70, 0)) for k in (1, -1)]
    A = a+.145; o = [(A*math.cos(math.pi*i/n), y0+A*math.sin(math.pi*i/n)) for i in range(n+1)]; slab([(-A, .02), (-a, .02)]+arc[::-1]+[(a, .02), (A, .02)]+o, .20, C['trim'], root, T(0, 0, zf-.060), .018, 2)
    for k in (1, -1):
        B(.390, .245, .36, T(k*(w/2-.155), .1225, zf-.120), C['trim']); B(.30, .240, .40, T(k*(w/2-.100), .120, -zf+.15), C['trim'])
    # the band with its rivets, the pennant hanging from it, its strip going up over the wall
    B(w+.075, .295, d+.075, T(0, 1.532, 0), C['band'], .026)
    for i in range(5): ball(1, C['rivet'], root, T((i-2)*.300, 1.532, zf+.040)@S(.050, .050, .028), 16)
    for k in (1, -1): [ball(1, C['rivet'], root, T(k*(w/2+.040), 1.532, (i-1.5)*.285)@S(.028, .050, .050), 16) for i in range(4)]
    slab([(-.133, 1.392), (.133, 1.392), (.133, 1.108), (0, .985), (-.133, 1.108)], .030, C['hem'], root, T(0, 0, zf+.014), .006, 1); slab([(-.108, 1.392), (.108, 1.392), (.108, 1.120), (0, 1.018), (-.108, 1.120)], .030, C['flag'], root, T(0, 0, zf+.024), .006, 1)
    # the top: a floor, a low wall and four corners standing up
    B(w-.10, .10, d-.10, T(0, 1.70, 0), C['trim']);
    for k in (1, -1): B(w-.04, .16, .17, T(0, 1.745, k*(zf-.100)), C['top']); B(.17, .16, d-.04, T(k*(w/2-.100), 1.745, 0), C['top'])
    for kx in (1, -1):
        for kz in (1, -1): x, z = kx*(w/2), kz*zf; c, t, h = .47, .20, .33; o = [(0, 0), (-kx*c, 0), (-kx*c, -kz*t), (-kx*t, -kz*t), (-kx*t, -kz*c*.86), (0, -kz*c*.86)]; v = [(x+p*1.012, y, z+q*1.012) for y in (1.68, 1.68+h) for p, q in o]; m = 6; f = [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[tuple(range(m))[::-1], tuple(range(m, 2*m))]; e = mesh(v, f, C['top'], root); b = bmesh.new(); b.from_mesh(e.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(e.data); b.free(); bevel(e, .030, 3)
    box(.235, .25, .030, C['flag'], root, T(0, 1.765, zf+.004), .006, 1)
def keep():
    """the second tower: sand-coloured stone with a gray-green trim and a blue band. Its middle is at x 0, z 0; the front wall stands at z +.61"""
    root = named('root'); fort(root, dict(wall=mat('wall', '#d3c3a2', .8, 0, .25), trim=mat('trim', '#80877c', .75, 0, .3), band=mat('band', '#1f63cc', .48, 0, .4, coat=.2), rivet=mat('rivet', '#b4c2ae', .4, .2, .5), flag=mat('flag', '#2f86dc', .6, 0, .3), hem=mat('hem', '#eef2f0', .55), top=mat('top', '#ddceae', .78, 0, .25), dark=mat('dark', '#0c0d12', .9))); return root
def ballista():
    """the great crossbow on the second tower: it stands on y 0 (the tower's upper floor). bones: turn (the toothed ring and the block, turned towards the target), tilt > bow, tilt > bolts (nine arrows in a fan). It points to -z"""
    root = named('root'); GR = mat('gear', '#4b4b5a', .5, .15, .45); GE = mat('tooth', '#6a6a7c', .45, .15, .5); W = mat('wood', '#a8542c', .55, 0, .4); W2 = mat('rail', '#5c3a30', .6); BL = mat('blue', '#2a7be0', .4, 0, .5, coat=.4); CY = mat('gem', '#5fd6ff', .22, 0, .7, coat=.8); G = mat('brass', '#d8c08a', .35, .4, .5); SH = mat('shaft', '#dd9a48', .5, 0, .4); HD = mat('head', '#8e94a8', .34, .4, .55); SG = mat('string', '#f0d27a', .5)
    t = named('turn', root); n = 8; o = []
    for i in range(n): c = i*360/n; o += [(math.cos(math.radians(c+q))*r, math.sin(math.radians(c+q))*r) for q, r in ((-13, .555), (-10, .650), (10, .650), (13, .555), (18, .545), (27, .545))]
    m = 48; inn = [(math.cos(2*math.pi*i/m)*.335, math.sin(2*math.pi*i/m)*.335) for i in range(m)]; m = len(o); inn = [(math.cos(math.atan2(y, x))*.335, math.sin(math.atan2(y, x))*.335) for x, y in o]
    v = [(x, y, -z) for y in (.0, .115) for x, z in o]+[(x, y, -z) for y in (.0, .115) for x, z in inn]; f = [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)]+[(2*m+i, 3*m+i, 3*m+(i+1) % m, 2*m+(i+1) % m) for i in range(m)]+[(m+i, m+(i+1) % m, 3*m+(i+1) % m, 3*m+i) for i in range(m)]+[(i, 2*m+i, 2*m+(i+1) % m, (i+1) % m) for i in range(m)]
    e = mesh(v, f, GR, t); b = bmesh.new(); b.from_mesh(e.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(e.data); b.free(); bevel(e, .016, 2, 40); torus(.44, .014, GE, t, T(0, .118, 0), 40, 6); cyl(.34, .34, .05, W2, t, None, 28, .01)
    box(.25, .30, .27, W, t, T(0, .19, .02), .026, 3); box(.30, .06, .32, W2, t, T(0, .07, .02), .018, 2)
    for k in (1, -1): slab([(-.10, 0), (.10, 0), (.07, .22), (-.07, .22)], .05, G, t, T(k*.150, .20, .02)@R('y', 90), .014, 2); cyl(.045, .045, .04, W2, t, T(k*.165, .36, .02)@R('z', -k*90), 14, .008)
    p = named('tilt', t, T(0, .385, .02)); box(.155, .115, .92, W2, p, T(0, 0, -.10), .022, 3); box(.105, .03, .90, W, p, T(0, .066, -.10), .008, 2); box(.21, .19, .13, W2, p, T(0, -.005, .335), .026, 3); slab([(0, .062), (.062, 0), (0, -.062), (-.062, 0)], .030, CY, p, T(0, -.005, .405), .008, 1); torus(.068, .012, G, p, T(0, -.005, .398)@R('x', 90)@R('y', 45), 4, 6)
    w = named('bow', p, T(0, .01, -.44)); q = [(-.66, .02, .235), (-.60, .015, .140), (-.46, .005, .040), (-.25, 0, -.022), (0, 0, -.040), (.25, 0, -.022), (.46, .005, .040), (.60, .015, .140), (.66, .02, .235)]
    tube(q, [.024, .036, .046, .052, .056, .052, .046, .036, .024], W, w, None, 12, 1.45); box(.20, .15, .13, BL, w, T(0, 0, -.035), .026, 3)
    for k in (1, -1): tube([(k*.40, .003, .012), (k*.50, .008, .064), (k*.58, .013, .122)], [.058, .056, .048], BL, w, None, 12, 1.4); spike(.052, .20, CY, w, T(k*.655, .02, .205)@R('y', k*8)@R('x', -58)@R('z', -k*24), 8); ball(.050, BL, w, T(k*.645, .02, .215), 14); limb((k*.640, .03, .225), (0, .075, .62), .0085, .0085, SG, w, None, 6)
    a = named('bolts', p, T(0, .085, .19))
    for i in range(9):
        g = R('y', (4-i)*9.4)@R('x', .8*abs(i-4)); L = 1.06; limb((0, 0, 0), (0, 0, -L*.84), .0245, .0245, SH, a, g, 10); mesh([(-.078, 0, 0), (0, 0, .050), (.078, 0, 0), (0, 0, -.050), (0, .265, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], HD, a, g@T(0, 0, -L*.80)@R('x', -90))
    return root
def spire():
    """the last tower, which the ad never reaches: the same walls in white stone with gold, four golden claws and a great crystal in two rings between them. bones: gem, halo, halo2"""
    root = named('root'); GO = mat('gold', '#efb638', .28, .55, .5, coat=.5); fort(root, dict(wall=mat('wall', '#dfe6f2', .62, 0, .35, coat=.15), trim=mat('trim', '#e2a72c', .34, .5, .5, coat=.3), band=mat('band', '#1c46b8', .40, 0, .5, coat=.4), rivet=mat('rivet', '#7fe4ff', .2, 0, .7, coat=.8), flag=mat('flag', '#2456d8', .5, 0, .3), hem=mat('hem', '#ffe08a', .4, .3), top=mat('top', '#f1f5fb', .6, 0, .35, coat=.15), dark=mat('dark', '#0a1430', .9)))
    cyl(.52, .44, .10, GO, root, T(0, 1.75, 0), 36, .02); cyl(.36, .26, .16, mat('stem', '#1c46b8', .4, 0, .5, coat=.4), root, T(0, 1.84, 0), 28, .03)
    for i in range(4): M = R('y', 45+i*90); tube([(0, 1.80, .36), (0, 1.94, .52), (0, 2.18, .60), (0, 2.42, .54), (0, 2.60, .39)], [.080, .074, .062, .044, .010], GO, root, M, 14, 1.25); ball(.075, mat('stem', '#1c46b8') if False else GO, root, M@T(0, 1.83, .40), 14)
    C = mat('crystal', '#58d4ff', .12, 0, .8, coat=1.); g = named('gem', root, T(0, 2.44, 0)); n = 6; v = [(0, -.46, 0)]+[(math.sin(i*2*math.pi/n)*.215, -.13, math.cos(i*2*math.pi/n)*.215) for i in range(n)]+[(math.sin((i+.5)*2*math.pi/n)*.245, .09, math.cos((i+.5)*2*math.pi/n)*.245) for i in range(n)]+[(0, .54, 0)]
    f = [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(1+i, 1+(i+1) % n, 7+i) for i in range(n)]+[(1+(i+1) % n, 7+(i+1) % n, 7+i) for i in range(n)]+[(7+i, 7+(i+1) % n, 13) for i in range(n)]; bevel(mesh(v, f, C, g), .010, 1, 5)
    for nm, R_ in (('halo', .43), ('halo2', .52)): q = named(nm, root, T(0, 2.44, 0)); lathe([(R_-.028, -.012), (R_+.028, -.012), (R_+.032, 0), (R_+.028, .012), (R_-.028, .012), (R_-.032, 0), (R_-.028, -.012)], GO, q, None, 44, 60); [slab([(0, .05), (.036, 0), (0, -.05), (-.036, 0)], .035, C, q, R('y', a)@T(0, 0, R_), .008, 1) for a in (0, 120, 240)]
    return root
def jamb():
    """one end post of the x99 gate: wood between a gray cap and a gray foot, .68 high"""
    root = named('root'); W = mat('wood', '#b0652c', .62, 0, .35); G = mat('stone', '#a3a3a6', .75, 0, .3); box(.140, .58, .120, W, root, T(0, .34, 0), .014, 2); box(.205, .070, .185, G, root, T(0, .035, 0), .016, 2); box(.205, .070, .185, G, root, T(0, .650, 0), .016, 2); return root
def sill():
    """the two posts of a +1 board, 1.05 apart outside, .59 high; the blue pane between them is the game's"""
    root = named('root'); W = mat('wood', '#b0652c', .62, 0, .35); G = mat('stone', '#a3a3a6', .75, 0, .3)
    for k in (1, -1): x = k*.470; box(.090, .50, .085, W, root, T(x, .295, 0), .010, 1); box(.140, .055, .130, G, root, T(x, .0275, 0), .012, 1); box(.140, .055, .130, G, root, T(x, .5625, 0), .012, 1)
    return root
from colossus import colossus
MODELS = dict(snub=snub, perch=perch, marksman=marksman, shaft=shaft, keep=keep, ballista=ballista, spire=spire, jamb=jamb, sill=sill, colossus=colossus)
