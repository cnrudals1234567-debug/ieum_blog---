import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont

# 사용: python make_imgs_gohyeon.py <압축해제폴더> <출력폴더>
SRC = sorted(glob.glob(sys.argv[1] + '/*/*.jpg'))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# 전: [0]세탁실발코니 [1]산쪽발코니 [2]작은창(벽얼룩) [3]주방 [4]발코니(배관)
# 후: [5]세탁실발코니 [6]세탁실코너 [7]산쪽발코니 [8]작은창 [9]주방
# 중: [10]철거후 창틀하단 [11][12][13]실내보양
P = SRC

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

WHITE = (255, 255, 255); INK = (24, 30, 40); MINT = (120, 220, 200)

def load(p):
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def crop_to(im, w, h, cy=0.5, cx=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def thumbnail():
    # 이번 변주: 블러 없이 사진을 살리고, 하단 그라데이션 + 좌측 정렬 제목
    im = crop_to(load(P[7]), 800, 800, cy=0.35)
    grad = Image.new('L', (1, 800))
    for y in range(800):
        t = max(0, (y - 330) / 470)
        grad.putpixel((0, y), int(235 * min(1, t * 1.15)))
    shade = Image.new('RGB', (800, 800), INK)
    im = Image.composite(shade, im, grad.resize((800, 800)))
    d = ImageDraw.Draw(im)
    x = 56
    d.text((x, 498), '거제 고현동 · KCC 창호', font=F(30, 600), fill=MINT)
    d.text((x, 540), '고현삼도아파트', font=F(76, 800), fill=WHITE)
    d.text((x, 630), '샷시교체 현장 기록', font=F(76, 800), fill=WHITE)
    d.rectangle((x, 735, x + 48, 739), fill=MINT)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

def photo(src, name, cy=0.45):
    crop_to(load(src), 800, 1000, cy=cy).save(f'{OUT}/{name}', quality=90)

def tag(d, x, y, text, bg):
    f = F(24, 700); w = d.textlength(text, font=f)
    d.rectangle((x, y, x + w + 28, y + 42), fill=bg)
    d.text((x + 14, y + 4), text, font=f, fill=WHITE)

def before_after(b, a, name, cyb=0.4, cya=0.4):
    # 이번 변주: 캡션 없이 사진만, 흰 여백 2px, 하단 좌측 사각 태그
    W, H = 800, 640
    im = Image.new('RGB', (W, H), WHITE)
    im.paste(crop_to(load(b), 399, H, cy=cyb), (0, 0))
    im.paste(crop_to(load(a), 399, H, cy=cya), (401, 0))
    d = ImageDraw.Draw(im)
    tag(d, 0, H - 42, 'BEFORE', (70, 74, 82)); tag(d, 401, H - 42, 'AFTER', (26, 127, 116))
    im.save(f'{OUT}/{name}', quality=90)

thumbnail()
photo(P[1],  '01_시공전_산쪽발코니창.jpg')
photo(P[11], '02_시공중_실내보양.jpg')
photo(P[13], '03_시공중_보양_주방쪽.jpg')
photo(P[10], '04_철거후_창틀하단.jpg', cy=0.5)
photo(P[0],  '05_시공전_세탁실발코니창.jpg')
photo(P[5],  '06_시공후_세탁실발코니.jpg')
photo(P[6],  '07_시공후_세탁실코너창.jpg')
photo(P[7],  '08_시공후_산쪽발코니창.jpg')
before_after(P[2], P[8], '09_전후비교_작은창.jpg')
before_after(P[3], P[9], '10_전후비교_주방창.jpg', cyb=0.3, cya=0.3)
print('done', len(os.listdir(OUT)))
