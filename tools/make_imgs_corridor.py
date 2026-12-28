# 복도식 아파트 창문 단열 이미지
# 실행: python make_imgs_corridor.py <거실창 사진.jpg> <작은방창 사진.jpg> <AI이미지폴더> <출력폴더>
# AI 이미지는 Codex 이미지 생성으로 제작 (2026-12-22)
import os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

LIVING, PHOTO, AI, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

NAVY = (31, 42, 68); TEAL = (26, 127, 116); BG = (244, 245, 247)
GRAY = (110, 116, 128); LG = (150, 155, 165); WHITE = (255, 255, 255)
LINE = (226, 229, 234); TEAL_L = (230, 243, 241); COLD = (222, 232, 245); WARM = (253, 240, 226)

def load(p):
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def flat(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, WHITE + (255,)); bg.alpha_composite(im)
    return bg.convert('RGB')

def crop_to(im, w, h, cy=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def ctext(d, y, text, font, fill, W=800, cx=None):
    w = d.textlength(text, font=font)
    x = (W - w) / 2 if cx is None else cx - w / 2
    d.text((x, y), text, font=font, fill=fill)

def card_base(h, sub, title):
    im = Image.new('RGB', (800, h), BG); d = ImageDraw.Draw(im)
    ctext(d, 44, sub, F(26, 400), GRAY)
    ctext(d, 82, title, F(46, 800), NAVY)
    d.line((370, 158, 430, 158), fill=TEAL, width=4)
    return im, d

def box(d, y, h, x0=60, x1=740, fill=WHITE):
    d.rounded_rectangle((x0, y, x1, y + h), radius=18, fill=fill, outline=LINE, width=2)

def num(d, x, y, n, color):
    d.ellipse((x, y, x + 44, y + 44), fill=color)
    f = F(24, 700); w = d.textlength(str(n), font=f)
    d.text((x + 22 - w / 2, y + 5), str(n), font=f, fill=WHITE)

def save(im, name):
    im.save(f'{OUT}/{name}', quality=92)


def ai(name):
    return os.path.join(AI, name + '.png')

def ai_mark(im, y=None):
    # AI 이미지 표시 (오른쪽 아래)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    t = 'AI 연출 이미지'; f = F(20, 500); w = d.textlength(t, font=f)
    y = im.height - 52 if y is None else y
    d.rounded_rectangle((im.width - w - 40, y, im.width - 16, y + 36), radius=18, fill=(0, 0, 0, 130))
    d.text((im.width - w - 28, y + 3), t, font=f, fill=(255, 255, 255, 235))
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')

def thumbnail():
    im = crop_to(load(ai('AI_복도')), 800, 800, cy=0.35).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    tag = '한파 전 창문 점검'; tf = F(28, 600)
    tw = d.textlength(tag, font=tf); x0 = (800 - tw) / 2 - 26
    d.rounded_rectangle((x0, 222, 800 - x0, 270), radius=24, outline=WHITE, width=2)
    ctext(d, 226, tag, tf, WHITE)
    big = F(84, 800)
    ctext(d, 300, '복도식 아파트', big, WHITE)
    ctext(d, 405, '작은방만 춥다면?', big, WHITE)
    d.line((370, 532, 430, 532), fill=WHITE, width=3)
    ctext(d, 555, '복도 쪽 창문 단열, 확인할 5가지', F(36, 400), WHITE)
    save(ai_mark(im), '00_썸네일.jpg')

def compare():
    im = Image.new('RGB', (800, 1080), WHITE)
    im.paste(ImageEnhance.Brightness(crop_to(load(LIVING), 800, 535, cy=0.42)).enhance(1.12), (0, 0))
    c = load(ai('AI_복도')); w, h = c.size
    im.paste(crop_to(c.crop((int(w * 0.18), int(h * 0.05), w, int(h * 0.72))), 800, 535, cy=0.35), (0, 545))
    im = ai_mark(im)
    d = ImageDraw.Draw(im)
    for y, t, col in [(20, '거실 창 앞에는 발코니', NAVY), (565, '작은방 창 앞에는 바로 복도', TEAL)]:
        f = F(30, 700); tw = d.textlength(t, font=f)
        d.rounded_rectangle((20, y, 20 + tw + 44, y + 58), radius=12, fill=col)
        d.text((42, y + 7), t, font=f, fill=WHITE)
    save(im, '01_거실창과_작은방창.jpg')

def ai_photo(src, name):
    save(ai_mark(crop_to(load(ai(src)), 800, 600)), name)

def card_split():
    cols = [('창을 먼저 볼 집', NAVY, ['홑창에 유리도 한 장', '종이가 힘없이 빠져요', '창이 끝까지 안 잠겨요', '창틀이 틀어졌어요']),
            ('벽도 같이 볼 집', TEAL, ['창 옆 벽이 차가워요', '벽 모서리가 젖어요', '벽지에 곰팡이가 펴요', '틈을 막아도 냉기가 남아요'])]
    im, d = card_base(690, '바꾸기 전에 먼저 나눠 보세요', '창 문제일까, 벽 문제일까')
    for i, (t, c, ls) in enumerate(cols):
        x0 = 60 + i * 348; x1 = x0 + 332
        box(d, 200, 400, x0=x0, x1=x1)
        d.rounded_rectangle((x0 + 24, 226, x1 - 24, 282), radius=28, fill=c)
        ctext(d, 234, t, F(27, 700), WHITE, cx=(x0 + x1) / 2)
        for k, l in enumerate(ls):
            yy = 318 + k * 66
            d.ellipse((x0 + 26, yy + 12, x0 + 36, yy + 22), fill=c)
            d.text((x0 + 48, yy), l, font=F(24, 400), fill=NAVY)
    ctext(d, 628, '두 쪽 모두 해당하면 창과 벽을 함께 점검하세요', F(23, 400), LG)
    save(im, '05_창문제_벽문제_구분.jpg')

def photo():
    save(ImageEnhance.Brightness(crop_to(load(PHOTO), 800, 800, cy=0.42)).enhance(1.12), '06_불투명유리_작은방창.jpg')

thumbnail(); compare(); card_split(); photo()
ai_photo('AI_종이확인', '02_종이로_틈확인.jpg')
ai_photo('AI_물방울', '03_창가_물방울.jpg')
ai_photo('AI_뽁뽁이', '04_뽁뽁이와_문풍지.jpg')
print('\n'.join(sorted(os.listdir(OUT))))
