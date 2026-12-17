import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont

# 사용: python make_imgs_ilsin.py <압축해제폴더(사진이 바로 들어 있는 폴더)> <출력폴더>
SRC = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
def P(n): return glob.glob(f'{SRC}/*_{n}.jpg')[0]
# 후: 03 발코니통창, 04 발코니기둥쪽, 07 다용도실창, 08 주방창, 09 작은방창
# 전: 10 발코니통창, 11 다용도실창, 12 세탁실창, 13 발코니코너, 14 발코니기둥쪽, 15 주방창, 16 작은방창

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

WHITE = (255, 255, 255); NAVY = (31, 42, 68); TEAL = (26, 127, 116); GRAY = (96, 100, 108)

def load(p): return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def crop_to(im, w, h, cy=0.5, cx=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def thumbnail():
    # 이번 변주: 사진 전면 + 하단 그라데이션, 좌측 정렬 (블러 없음)
    im = crop_to(load(P('03')), 800, 800, cy=0.45)
    grad = Image.new('L', (1, 800))
    for y in range(800):
        grad.putpixel((0, y), int(max(0, (y - 330) / 470) ** 1.2 * 235))
    shade = Image.new('RGB', (800, 800), (14, 22, 38))
    im = Image.composite(shade, im, grad.resize((800, 800)))
    d = ImageDraw.Draw(im)
    x = 52
    f = F(28, 600); tag = '광주 서구 · KCC 창호'
    d.rounded_rectangle((x, 520, x + d.textlength(tag, font=f) + 40, 568), radius=24, outline=WHITE, width=2)
    d.text((x + 20, 525), tag, font=f, fill=WHITE)
    d.text((x, 590), '일신아파트 샷시교체', font=F(70, 800), fill=WHITE)
    d.rectangle((x, 688, x + 70, 692), fill=(150, 225, 210))
    d.text((x, 710), '긴 발코니 통창, 어디부터 볼까?', font=F(36, 500), fill=WHITE)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

def photo(n, name, cy=0.45, w=800, h=1000):
    crop_to(load(P(n)), w, h, cy=cy).save(f'{OUT}/{name}', quality=90)

def before_after(b, a, name, cap, cyb=0.45, cya=0.45, H=640):
    # 이번 변주: 좌우 배치 + 사진 하단 띠 라벨 + 아래 캡션 1줄
    W = 800; CAP = 64
    im = Image.new('RGB', (W, H + CAP), (244, 245, 247))
    im.paste(crop_to(load(P(b)), 397, H, cy=cyb), (0, 0))
    im.paste(crop_to(load(P(a)), 397, H, cy=cya), (403, 0))
    d = ImageDraw.Draw(im)
    for x0, text, col in [(0, '시공 전', GRAY), (403, '시공 후', TEAL)]:
        d.rectangle((x0, H - 46, x0 + 397, H), fill=col)
        f = F(26, 700); tw = d.textlength(text, font=f)
        d.text((x0 + (397 - tw) / 2, H - 42), text, font=f, fill=WHITE)
    f = F(25, 500); tw = d.textlength(cap, font=f)
    d.text(((W - tw) / 2, H + 15), cap, font=f, fill=NAVY)
    im.save(f'{OUT}/{name}', quality=90)

def stacked(b, a, name, cap, cyb=0.5, cya=0.5):
    # 가로 사진용: 위아래 배치 + 좌상단 띠 라벨 + 아래 캡션
    W, h, CAP = 800, 450, 64
    im = Image.new('RGB', (W, h * 2 + 6 + CAP), (244, 245, 247))
    im.paste(crop_to(load(P(b)), W, h, cy=cyb), (0, 0))
    im.paste(crop_to(load(P(a)), W, h, cy=cya), (0, h + 6))
    d = ImageDraw.Draw(im)
    for y0, text, col in [(0, '시공 전', GRAY), (h + 6, '시공 후', TEAL)]:
        d.rectangle((0, y0 + 18, 150, y0 + 64), fill=col)
        d.text((24, y0 + 22), text, font=F(26, 700), fill=WHITE)
    f = F(25, 500); tw = d.textlength(cap, font=f)
    d.text(((W - tw) / 2, h * 2 + 6 + 15), cap, font=f, fill=NAVY)
    im.save(f'{OUT}/{name}', quality=90)

thumbnail()
photo('10', '01_시공전_발코니통창.jpg', cy=0.5)
photo('13', '02_시공전_발코니기둥.jpg', cy=0.5)
photo('03', '03_시공후_발코니통창.jpg', cy=0.5)
before_after('14', '04', '04_전후비교_발코니기둥쪽.jpg', '기둥 옆 구간 시공 전후')
before_after('11', '07', '05_전후비교_다용도실창.jpg', '가스계량기 옆 다용도실 창', cyb=0.4, cya=0.4)
photo('12', '06_시공전_다용도실_세탁기옆창.jpg', cy=0.5)
stacked('15', '08', '07_전후비교_주방창.jpg', '싱크대 위 주방 창', cyb=0.62, cya=0.45)
stacked('16', '09', '08_전후비교_작은방창.jpg', '붙박이장 옆 작은 창', cyb=0.45, cya=0.45)
print('done', len(os.listdir(OUT)))
