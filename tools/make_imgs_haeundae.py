import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sorted(glob.glob(sys.argv[1] + '/*/*.jpg'))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# 전: [1]발코니코너 [3]발코니통로 [5]방창(격자유리) [6][7]다용도실 큰창
# 중: [9]실내보양 [10]사다리차 / 후: [11]작은방 [13]발코니코너 [14]발코니통로 [15]방창 [16]다용도실
P = SRC

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

NAVY = (31, 42, 68); TEAL = (26, 127, 116); BG = (244, 245, 247)
GRAY = (110, 116, 128); LG = (150, 155, 165); WHITE = (255, 255, 255)

def load(p):
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def crop_to(im, w, h, cy=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def ctext(d, y, text, font, fill, W=800):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)

def thumbnail():
    im = crop_to(load(P[16]), 800, 800, cy=0.4).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    tag = '부산 해운대 중동 · KCC'; tf = F(28, 600)
    tw = d.textlength(tag, font=tf); px = 26
    x0 = (800 - tw) / 2 - px
    d.rounded_rectangle((x0, 222, 800 - x0, 270), radius=24, outline=WHITE, width=2)
    ctext(d, 226, tag, tf, WHITE)
    big = F(84, 800)
    ctext(d, 300, '동일아파트', big, WHITE)
    ctext(d, 405, '샷시교체 후기', big, WHITE)
    d.line((370, 532, 430, 532), fill=WHITE, width=3)
    ctext(d, 555, '사다리차로 큰 창까지, 갈색에서 화이트로', F(34, 400), WHITE)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

def photo(src, name, w=800, h=1000, cy=0.45):
    crop_to(load(src), w, h, cy=cy).save(f'{OUT}/{name}', quality=90)

def label(d, x, y, text, bg):
    f = F(26, 700); w = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + w + 36, y + 46), radius=23, fill=bg)
    d.text((x + 18, y + 4), text, font=f, fill=WHITE)

def before_after(b, a, name, caption):
    W, H = 800, 620
    im = Image.new('RGB', (W, H + 150), BG)
    pb = crop_to(load(b), 392, H, cy=0.4); pa = crop_to(load(a), 392, H, cy=0.4)
    im.paste(pb, (0, 0)); im.paste(pa, (408, 0))
    d = ImageDraw.Draw(im)
    label(d, 20, 20, '시공 전', (90, 96, 108)); label(d, 428, 20, '시공 후', TEAL)
    ctext(d, H + 40, caption[0], F(32, 700), NAVY)
    ctext(d, H + 90, caption[1], F(24, 400), GRAY)
    im.save(f'{OUT}/{name}', quality=90)

def card_base(h, sub, title):
    im = Image.new('RGB', (800, h), BG); d = ImageDraw.Draw(im)
    ctext(d, 44, sub, F(26, 400), GRAY)
    ctext(d, 82, title, F(46, 800), NAVY)
    d.line((370, 158, 430, 158), fill=TEAL, width=4)
    return im, d

def box(d, y, h):
    d.rounded_rectangle((60, y, 740, y + h), radius=18, fill=WHITE, outline=(226, 229, 234), width=2)

def num(d, x, y, n, color):
    d.ellipse((x, y, x + 44, y + 44), fill=color)
    f = F(24, 700); w = d.textlength(str(n), font=f)
    d.text((x + 22 - w / 2, y + 5), str(n), font=f, fill=WHITE)

def card_check():
    items = [('관리사무소에 작업 날짜 알리기', '단지마다 사다리차 사용 절차가 다릅니다'),
             ('사다리차 세울 자리 확인', '화단·주차 차량 위치를 미리 봐 두기'),
             ('바람 강한 날은 일정 조정', '안전을 위해 작업 날짜를 미룰 수 있습니다'),
             ('견적서 사다리차 비용', '포함인지 별도인지 확인하기')]
    im, d = card_base(850, '큰 창 교체 전에', '사다리차 시공 체크 4가지')
    y = 200
    for i, (t, s) in enumerate(items):
        box(d, y, 136)
        num(d, 90, y + 28, i + 1, TEAL if i == 3 else NAVY)
        d.text((158, y + 24), t, font=F(32, 700), fill=TEAL if i == 3 else NAVY)
        d.text((158, y + 76), s, font=F(24, 400), fill=GRAY)
        y += 152
    ctext(d, 808, '실측 때 반입 방법까지 같이 정하면 일정이 수월합니다', F(23, 400), LG)
    im.save(f'{OUT}/06_사다리차시공체크.jpg', quality=92)

def card_faq():
    qa = [('사다리차 없이도 샷시 교체가 되나요?', ['창이 작아 엘리베이터에 들어가면 가능합니다.', '발코니 큰 창은 사다리차를 쓰는 경우가 많습니다.']),
          ('바람 부는 날에도 사다리차 작업을 하나요?', ['바람이 강하면 안전을 위해', '작업 날짜를 미룹니다.'])]
    im, d = card_base(640, 'FAQ', '자주 묻는 질문')
    y = 200
    for q, a in qa:
        box(d, y, 190)
        d.text((92, y + 24), 'Q', font=F(32, 800), fill=TEAL)
        d.text((132, y + 26), q, font=F(28, 700), fill=NAVY)
        d.text((92, y + 84), 'A', font=F(32, 800), fill=LG)
        d.text((132, y + 86), a[0], font=F(24, 400), fill=GRAY)
        d.text((132, y + 122), a[1], font=F(24, 400), fill=GRAY)
        y += 210
    im.save(f'{OUT}/12_자주묻는질문.jpg', quality=92)

thumbnail()
photo(P[1], '01_시공전_발코니코너창.jpg')
photo(P[3], '02_시공전_발코니창.jpg')
photo(P[6], '03_시공전_다용도실창.jpg', cy=0.5)
photo(P[10], '04_시공중_사다리차.jpg', cy=0.3)
photo(P[9], '05_시공중_실내보양.jpg')
card_check()
before_after(P[5], P[15], '07_전후비교_방창.jpg', ('방 창, 격자 유리에서 반투명 유리로', '가운데 두 짝은 반투명, 양쪽은 투명 유리'))
before_after(P[7], P[16], '08_전후비교_다용도실창.jpg', ('다용도실 큰 창, 갈색에서 화이트로', '벽 한 면을 채우던 창을 화이트 프레임으로'))
photo(P[13], '09_시공후_발코니코너창.jpg')
photo(P[14], '10_시공후_발코니창.jpg')
photo(P[11], '11_시공후_작은방창.jpg', cy=0.5)
card_faq()
print('\n'.join(sorted(os.listdir(OUT))))
