# 연말 감사 프로모션 이미지 (이벤트 페이지 톤: 딥브라운 · 샴페인골드 · 크림)
# 실행: python make_imgs_yearend.py <이미지소스폴더> <출력폴더>
#   소스폴더: 홈페이지·브랜드검색 이미지를 한 폴더에 둔 것
# (이전 텍스트 카드 버전: make_imgs_yearend_v1_textcard.py)
import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
def src(prefix):
    return sorted(glob.glob(os.path.join(SRC, prefix + '*')))[0]

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

DEEP = (42, 34, 29); BROWN = (59, 48, 41); BRONZE = (122, 90, 60)
CHAMP = (233, 211, 168); GOLD = (222, 182, 140); CREAM = (246, 236, 216)
IVORY = (248, 245, 240); SUB = (110, 101, 93); WHITE = (255, 255, 255)

def load(p):
    im = ImageOps.exif_transpose(Image.open(p))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, WHITE + (255,))
        bg.alpha_composite(im); im = bg
    return im.convert('RGB')

def crop_to(im, w, h, cx=0.5, cy=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    return m

def gradient(im, y0, y1, color, a0=0, a1=255):
    ov = Image.new('RGBA', im.size, color + (0,)); d = ImageDraw.Draw(ov)
    for y in range(y0, im.height):
        t = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        d.line((0, y, im.width, y), fill=color + (int(a0 + (a1 - a0) * t),))
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')

def ctext(d, y, text, font, fill, W=800, cx=None):
    w = d.textlength(text, font=font)
    x = (W - w) / 2 if cx is None else cx - w / 2
    d.text((x, y), text, font=font, fill=fill)

def pill(d, cx, y, text, font, fill, color, outline=None, padx=26, h=None):
    w = d.textlength(text, font=font); h = h or font.size + 22
    box = (cx - w / 2 - padx, y, cx + w / 2 + padx, y + h)
    if outline: d.rounded_rectangle(box, radius=h // 2, outline=outline, width=2)
    else: d.rounded_rectangle(box, radius=h // 2, fill=fill)
    ctext(d, y + (h - font.size) / 2 - font.size * 0.17, text, font, color, cx=cx)

def rule(d, y, color=GOLD, w=70):
    d.line((400 - w / 2, y, 400 + w / 2, y), fill=color, width=3)

def sparkle(d, x, y, s, color):
    d.polygon([(x, y - s), (x + s * .22, y - s * .22), (x + s, y), (x + s * .22, y + s * .22),
               (x, y + s), (x - s * .22, y + s * .22), (x - s, y), (x - s * .22, y - s * .22)], fill=color)

def save(im, name):
    im.save(f'{OUT}/{name}', quality=92); print(name)

# ---------- 00 썸네일 (블로그 썸네일 규칙 + 골드 포인트) ----------
def thumbnail():
    im = crop_to(load(src('living-tree-window')), 800, 800, cx=0.35).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    pill(d, 400, 222, '연말 감사 프로모션', F(28, 600), None, CHAMP, outline=CHAMP, h=48)
    big = F(84, 800)
    ctext(d, 300, '연말 샷시 교체', big, WHITE)
    ctext(d, 405, '방문상담 혜택은?', big, WHITE)
    rule(d, 532, CHAMP, 60)
    ctext(d, 555, '12.8 ~ 1.3 · 상담 전 준비할 5가지', F(36, 400), CHAMP)
    save(im, '00_썸네일.jpg')

# ---------- 01 키비주얼 ----------
def key_visual():
    W, H = 800, 1000
    im = crop_to(load(src('hero-warm-pc')), W, 640, cx=0.62)
    canvas = Image.new('RGB', (W, H), DEEP); canvas.paste(im, (0, 0))
    canvas = gradient(canvas, 380, 640, DEEP, 0, 255)
    d = ImageDraw.Draw(canvas)
    for x, y, s in [(110, 120, 14), (690, 90, 10), (640, 260, 7), (160, 300, 8)]:
        sparkle(d, x, y, s, CHAMP)
    ctext(d, 470, '창호마스터 이음', F(30, 600), GOLD)
    ctext(d, 520, '연말 감사', F(104, 800), CREAM)
    ctext(d, 645, '프로모션', F(104, 800), CREAM)
    rule(d, 785, GOLD, 80)
    ctext(d, 808, '무료 방문상담 신청하고 연말 사은품 받으세요', F(30, 400), CREAM)
    pill(d, 400, 880, '2026. 12. 8 (화)  ~  2027. 1. 3 (일)', F(28, 700), CHAMP, DEEP, h=62, padx=36)
    save(canvas, '01_연말감사프로모션.jpg')

# ---------- 02 참여 방법 ----------
def how_to():
    W, H = 800, 1000
    bg = crop_to(load(src('bokeh-tree-window')), W, H, cx=0.6).filter(ImageFilter.GaussianBlur(3))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    bg = gradient(bg, 0, H, DEEP, 120, 200)
    d = ImageDraw.Draw(bg)
    ctext(d, 70, 'HOW TO JOIN', F(24, 600), GOLD)
    ctext(d, 108, '참여 방법은 간단해요', F(54, 800), CREAM)
    rule(d, 196, GOLD)
    steps = [('STEP 1', '무료 방문상담 신청', '1월 3일(일) 밤 11시 59분까지'),
             ('STEP 2', '방문 일정 확정', '담당자와 전화·문자로 · 1월 6일(수) 18시까지'),
             ('STEP 3', '당첨 발표 · 사은품 발송', '1월 7일(목) 14시 발표 · 1월 8일부터 발송')]
    y = 250
    for i, (s, t, sub) in enumerate(steps):
        hi = i == 1
        card = Image.new('RGB', (680, 190), CHAMP if hi else IVORY)
        bg.paste(card, (60, y), rounded(card, 22))
        d.ellipse((92, y + 45, 192, y + 145), fill=DEEP if hi else BROWN)
        ctext(d, y + 66, s.split()[0], F(18, 700), GOLD, cx=142)
        ctext(d, y + 86, s.split()[1], F(40, 800), CREAM, cx=142)
        d.text((222, y + 48), t, font=F(36, 800), fill=DEEP)
        d.text((222, y + 104), sub, font=F(23, 400), fill=BRONZE if hi else SUB)
        if i < 2:
            d.polygon([(388, y + 198), (412, y + 198), (400, y + 214)], fill=GOLD)
        y += 222
    ctext(d, 925, '방문 일정이 확정되어야 혜택 대상이 됩니다 · 같은 연락처 1회 응모', F(22, 400), CHAMP)
    save(bg, '02_참여방법.jpg')

# ---------- 03 사은품 ----------
def gifts():
    W, H = 800, 1180
    im = Image.new('RGB', (W, H), BROWN); d = ImageDraw.Draw(im)
    for x, y, s in [(120, 70, 12), (690, 110, 9), (80, 180, 6), (720, 40, 6)]:
        sparkle(d, x, y, s, GOLD)
    ctext(d, 62, 'GIFT', F(24, 600), GOLD)
    ctext(d, 100, '연말 감사 사은품', F(58, 800), CREAM)
    rule(d, 192, GOLD)
    y = 230
    card = Image.new('RGB', (680, 300), IVORY); im.paste(card, (60, y), rounded(card, 24))
    sb = crop_to(load(src('sbux')), 260, 260)
    im.paste(sb, (80, y + 20), rounded(sb, 18))
    pill(d, 516, y + 58, '방문 일정 확정 시 모두', F(24, 700), DEEP, CHAMP, h=48)
    ctext(d, y + 132, '스타벅스', F(44, 800), DEEP, cx=516)
    ctext(d, y + 192, '톨 사이즈 음료 쿠폰', F(30, 600), BRONZE, cx=516)
    y = 575
    ctext(d, y, '+  상품권 추첨  총 35명', F(36, 800), CHAMP)
    y += 70
    items = [('ssg', '신세계 상품권', '30만 원', '5명'),
             ('outback', '아웃백 상품권', '10만 원', '10명'),
             ('baemin', '배달의민족 상품권', '5만 원', '20명')]
    for p, n, amt, cnt in items:
        card = Image.new('RGB', (680, 140), IVORY); im.paste(card, (60, y), rounded(card, 20))
        g = load(src(p)); g.thumbnail((200, 104), Image.LANCZOS)
        im.paste(g, (80 + (200 - g.width) // 2, y + (140 - g.height) // 2), rounded(g, 10))
        d.text((310, y + 30), n, font=F(30, 800), fill=DEEP)
        d.text((310, y + 80), '1인 ' + amt, font=F(24, 400), fill=SUB)
        d.rounded_rectangle((590, y + 40, 710, y + 100), radius=30, fill=DEEP)
        ctext(d, y + 50, cnt, F(30, 800), CHAMP, cx=650)
        y += 156
    ctext(d, 1118, '1인(같은 연락처)당 1종 당첨 · 1월 8일부터 모바일 교환권 순차 발송', F(22, 400), CHAMP)
    save(im, '03_사은품.jpg')

# ---------- 04 6종 무상 업그레이드 ----------
def upgrade():
    items = [('04-', '로이유리(Low-E)', '열 손실을 줄이는 코팅'),
             ('06-', '아르곤가스', '유리 사이 단열 보완'),
             ('05-', '단열간봉', '유리 사이 열전달 감소'),
             ('01-', '윈드가드', '창 틈새 기밀성 보완'),
             ('03-', '블랙 스탠망', '시야가 선명한 방충망'),
             ('02-', '방충망 핸들', '편리한 여닫음')]
    W, H = 800, 1040
    im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 250), fill=DEEP)
    for x, y, s in [(110, 60, 10), (700, 80, 12), (660, 190, 6)]:
        sparkle(d, x, y, s, GOLD)
    pill(d, 400, 44, '12월 창호교체 특별혜택', F(24, 700), CHAMP, DEEP, h=48)
    ctext(d, 112, '6종 무상 업그레이드', F(62, 800), CREAM)
    ctext(d, 196, '단열부터 방충망까지, 기본에 더해 드려요', F(26, 400), CHAMP)
    cw, gap, x0, y0 = 216, 16, 60, 290
    for i, (p, t, s) in enumerate(items):
        cx = x0 + (i % 3) * (cw + gap); cy = y0 + (i // 3) * 350
        card = Image.new('RGB', (cw, 334), IVORY); im.paste(card, (cx, cy), rounded(card, 20))
        ph = crop_to(load(src(p)), cw - 20, 210)
        im.paste(ph, (cx + 10, cy + 10), rounded(ph, 14))
        d.rounded_rectangle((cx + 18, cy + 20, cx + 80, cy + 50), radius=15, fill=DEEP)
        ctext(d, cy + 22, 'FREE', F(17, 800), CHAMP, cx=cx + 49)
        ctext(d, cy + 238, t, F(26, 800), DEEP, cx=cx + cw / 2)
        ctext(d, cy + 280, s, F(21, 400), SUB, cx=cx + cw / 2)
    ctext(d, 990, '적용 여부와 세부 조건은 브랜드·제품·시공 범위에 따라 다를 수 있습니다', F(21, 400), SUB)
    save(im, '04_무상업그레이드6종.jpg')

# ---------- 05 거실 창 ----------
def living():
    im = crop_to(load(src('img-10-promo-living')), 800, 600, cy=0.5)
    im = gradient(im, 400, 600, DEEP, 0, 220)
    d = ImageDraw.Draw(im)
    ctext(d, 520, '상담 전에 우리 집 창 상태부터 정리해 보세요', F(30, 700), CREAM)
    save(im, '05_거실창.jpg')

# ---------- 06·07 브랜드검색 이미지 ----------
def brand(p, name):
    load(src(p)).resize((800, 800), Image.LANCZOS).save(f'{OUT}/{name}', quality=92); print(name)

thumbnail(); key_visual(); how_to(); gifts(); upgrade(); living()
brand('brand2', '06_6개브랜드비교.jpg'); brand('brand3', '07_무료로켓견적.jpg')
