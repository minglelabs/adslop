"""Pictures for the 3D scenes: the phone's status bar over every frame of the feed, and one sheet with all 28 screens per frame.  python3 prep.py <folder>"""
import sys, os, glob
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; F = os.path.expanduser('~/Library/Fonts/Pretendard-SemiBold.otf'); BAR = 100
# six columns of 5 5 4 4 5 5; the games beside each other are unlike
COLS = ['snow ice horde pour pier', 'hill burg cart castle keg', 'army king skull net', 'gear sand gorge carjam', 'rift pumpkin sea cliff bridge', 'gold watch wool hedge fork']
WALL = [v for c in COLS for v in c.split()]
def bar():
    k = 3; im = Image.new('RGB', (1080*k, BAR*k), '#141720'); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 42*k); d.text((92*k, 52*k), '9:41', font=f, fill='#fff', anchor='lm'); x = 1080*k-92*k; y = 52*k
    d.rounded_rectangle((x-62*k, y-15*k, x-6*k, y+15*k), 9*k, outline='#c9cedb', width=3*k); d.rounded_rectangle((x-56*k, y-9*k, x-18*k, y+9*k), 4*k, fill='#fff'); d.rounded_rectangle((x-3*k, y-5*k, x+1*k, y+5*k), 2*k, fill='#c9cedb')
    for i in range(4): d.rounded_rectangle((x-(150-i*17)*k, y+(14-9-i*7)*k, x-(150-i*17-11)*k, y+14*k), 3*k, fill='#fff')
    return im.resize((1080, BAR), Image.LANCZOS)
def one(f):
    a = Image.open(f); b = Image.new('RGB', (1080, a.height+BAR)); b.paste(B, (0, 0)); b.paste(a, (0, BAR)); b.save(f.replace('/feed/', '/screen/'), quality=95)
def sheet(i):
    w, h = 281, 576; s = Image.new('RGB', (w*6, h*5))
    for n, v in enumerate(WALL): s.paste(Image.open(f'{D}/wall/{v}/{i:04d}.jpg').resize((w, h)), (n % 6*w, n//6*h))
    s.save(f'{D}/sheet/{i:04d}.jpg', quality=93)
B = bar()
if __name__ == '__main__':
    assert len(set(WALL)) == 28
    for n in 'screen', 'sheet': os.makedirs(f'{D}/{n}', exist_ok=True)
    with Pool(8) as p: p.map(one, sorted(glob.glob(D+'/feed/*.jpg'))); p.map(sheet, range(len(glob.glob(D+'/wall/king/*.jpg'))))
    print(Image.open(D+'/screen/0000.jpg').size)
