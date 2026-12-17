import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sorted(glob.glob(sys.argv[1] + '/*/*.jpg'))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
before = [s for s in SRC if '시공전' in s]
after = [s for s in SRC if '시공후' in s]
B1, B2, B3 = before
A1, A2, A3 = after  # A1 kitchen(=B3), A2 slide door(=B1), A3 small window(=B2)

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

# ---------- 00 thumbnail ----------
def thumbnail():
    im = crop_to(load(A1), 800, 800, cy=0.35).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    tag = '한겨울 시공 체크'; tf = F(28, 600)
    tw = d.textlength(tag, font=tf); px = 26
    x0 = (800 - tw) / 2 - px
    d.rounded_rectangle((x0, 222, 800 - x0, 270), radius=24, outline=WHITE, width=2)
    ctext(d, 226, tag, tf, WHITE)
    big = F(84, 800)
    ctext(d, 300, '겨울 샷시 교체', big, WHITE)
    ctext(d, 405, '영하에도 될까?', big, WHITE)
    d.line((370, 532, 430, 532), fill=WHITE, width=3)
    ctext(d, 555, '한겨울에 바꿀 때 확인할 5가지', F(36, 400), WHITE)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

# ---------- photo resize ----------
def photo(src, name, h=1000):
    crop_to(load(src), 800, h, cy=0.45).save(f'{OUT}/{name}', quality=90)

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

# ---------- info cards ----------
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

def card_weather():
    rows = [('기온', '평년보다 대체로 높음', '역대 가장 강한 엘니뇨 영향'),
            ('강수', '평년과 비슷하거나 많음', '눈·비 오는 날은 외부 마감 조정'),
            ('한파', '갑작스러운 한파 가능성', '한파 영향예보, 올겨울부터 이틀 전 발표')]
    im, d = card_base(720, '기상청 겨울 전망 기준', '올겨울 날씨와 샷시 시공')
    y = 200
    for i, (k, t, s) in enumerate(rows):
        box(d, y, 140)
        d.rounded_rectangle((88, y + 30, 178, y + 76), radius=12, fill=NAVY if i < 2 else TEAL)
        kw = d.textlength(k, font=F(26, 700)); d.text((133 - kw / 2, y + 34), k, font=F(26, 700), fill=WHITE)
        d.text((205, y + 26), t, font=F(32, 700), fill=NAVY if i < 2 else TEAL)
        d.text((205, y + 80), s, font=F(24, 400), fill=GRAY)
        y += 160
    ctext(d, 672, '시공일 2~3일 전 예보를 한 번 확인해 보세요', F(23, 400), LG)
    im.save(f'{OUT}/05_올겨울날씨.jpg', quality=92)

def card_compare():
    cols = ['봄·가을', '여름', '겨울']
    rows = [('시공 가능', ['가능', '가능', '가능']),
            ('실리콘·폼 경화', ['빠름', '빠름', '느림']),
            ('일정 변수', ['성수기', '장마·폭우', '한파·눈·비']),
            ('외풍·결로 확인', ['어려움', '어려움', '쉬움']),
            ('효과 체감', ['다음 겨울', '다음 겨울', '시공 당일'])]
    im, d = card_base(760, '겨울이라 안 되는 건 아닙니다', '계절별 샷시 시공 비교')
    x0, xs = 60, [60, 270, 427, 584, 740]
    y = 205
    d.rounded_rectangle((x0, y, 740, y + 62), radius=14, fill=NAVY)
    for i, c in enumerate(cols):
        col = TEAL if c == '겨울' else NAVY
        if c == '겨울':
            d.rounded_rectangle((xs[3], y, 740, y + 62), radius=14, fill=TEAL)
        f = F(26, 700); w = d.textlength(c, font=f)
        d.text(((xs[i + 1] + xs[i + 2]) / 2 - w / 2, y + 13), c, font=f, fill=WHITE)
    y += 74
    for k, vals in rows:
        d.rounded_rectangle((x0, y, 740, y + 74), radius=14, fill=WHITE)
        d.text((84, y + 20), k, font=F(25, 700), fill=NAVY)
        for i, v in enumerate(vals):
            f = F(25, 700 if i == 2 else 400); w = d.textlength(v, font=f)
            d.text(((xs[i + 1] + xs[i + 2]) / 2 - w / 2, y + 20), v, font=f, fill=TEAL if i == 2 else GRAY)
        y += 84
    ctext(d, 712, '계절마다 장단점이 있을 뿐, 겨울에도 시공은 가능합니다', F(23, 400), LG)
    im.save(f'{OUT}/06_계절별비교.jpg', quality=92)

def card_check():
    items = [('시공일 날씨', '한파 특보·눈·비 예보면 하루 이틀 미루기'),
             ('겨울용 자재', '저온용 우레탄폼·실리콘 사용 여부'),
             ('철거 순서·작업 시간', '방마다 철거-설치, 낮 시간 외부 마감'),
             ('실내 보양·난방', '가구·바닥 보양, 작업 중 난방 가능 여부'),
             ('시공 후 실리콘 관리', '며칠은 만지거나 닦지 않기')]
    im, d = card_base(1000, '상담 때 꼭 물어보세요', '한겨울 샷시 교체 체크 5가지')
    y = 200
    for i, (t, s) in enumerate(items):
        box(d, y, 136)
        num(d, 90, y + 28, i + 1, TEAL if i == 4 else NAVY)
        d.text((158, y + 24), t, font=F(32, 700), fill=TEAL if i == 4 else NAVY)
        d.text((158, y + 76), s, font=F(24, 400), fill=GRAY)
        y += 152
    ctext(d, 958, '날씨를 보고 날짜를 잡아 주는 업체가 믿을 만합니다', F(23, 400), LG)
    im.save(f'{OUT}/07_체크5가지.jpg', quality=92)

def card_faq():
    qa = [('영하에도 샷시 교체가 가능한가요?', ['가능합니다. 겨울용 자재를 쓰고', '낮 시간에 외부 마감을 끝내면 됩니다.']),
          ('겨울 시공, 실리콘이 떨어지지 않나요?', ['시공 온도를 지키고 물기 없이 마감하면', '계절과 관계없이 잘 붙습니다.'])]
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
    im.save(f'{OUT}/10_자주묻는질문.jpg', quality=92)

thumbnail()
photo(B1, '01_시공전_오래된창.jpg')
photo(B2, '02_시공전_작은방창.jpg')
before_after(B3, A1, '03_전후비교_주방창.jpg', ('주방 창, 하루 만에 교체', '방 하나씩 철거하고 바로 새 창을 답니다'))
photo(A2, '04_시공중_마감작업.jpg')
card_weather()
card_compare()
card_check()
photo(A3, '08_시공후_작은방창.jpg')
photo(A1, '09_시공후_주방창.jpg', h=900)
card_faq()
print('\n'.join(sorted(os.listdir(OUT))))
