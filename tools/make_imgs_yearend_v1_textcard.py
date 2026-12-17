# 연말 감사 프로모션 이미지
# 실행: python make_imgs_yearend.py <배경사진.jpg> <홈페이지이미지폴더> <출력폴더>
import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BGPHOTO, WEB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

def web(prefix):
    return glob.glob(os.path.join(WEB, prefix + '*'))[0]

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

NAVY = (31, 42, 68); TEAL = (26, 127, 116); BG = (244, 245, 247)
GRAY = (110, 116, 128); LG = (150, 155, 165); WHITE = (255, 255, 255)
LINE = (226, 229, 234); TEAL_L = (230, 243, 241)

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

# ---------- 00 썸네일 ----------
def thumbnail():
    im = crop_to(load(BGPHOTO), 800, 800, cy=0.3).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    tag = '연말 감사 프로모션'; tf = F(28, 600)
    tw = d.textlength(tag, font=tf); px = 26
    x0 = (800 - tw) / 2 - px
    d.rounded_rectangle((x0, 222, 800 - x0, 270), radius=24, outline=WHITE, width=2)
    ctext(d, 226, tag, tf, WHITE)
    big = F(84, 800)
    ctext(d, 300, '연말 샷시 교체', big, WHITE)
    ctext(d, 405, '방문상담 혜택은?', big, WHITE)
    d.line((370, 532, 430, 532), fill=WHITE, width=3)
    ctext(d, 555, '12.8 ~ 1.3 · 상담 전 준비할 5가지', F(36, 400), WHITE)
    save(im, '00_썸네일.jpg')

# ---------- 01 프로모션 안내 ----------
def card_promo():
    steps = [('무료 방문상담 신청', '2027년 1월 3일(일) 밤 11시 59분까지'),
             ('담당자와 방문 일정 확정', '전화 또는 문자 · 1월 6일(수) 오후 6시까지'),
             ('당첨자 발표', '1월 7일(목) 오후 2시 · 문자 개별 안내'),
             ('사은품 발송', '1월 8일(금)부터 모바일 교환권 순차 발송')]
    im, d = card_base(870, '창호마스터 이음 · 26.12.08 ~ 27.01.03', '연말 감사 프로모션')
    y = 200
    for i, (t, s) in enumerate(steps):
        last = i == 1
        box(d, y, 136, fill=TEAL_L if last else WHITE)
        num(d, 90, y + 28, i + 1, TEAL if last else NAVY)
        d.text((158, y + 24), t, font=F(32, 700), fill=TEAL if last else NAVY)
        d.text((158, y + 76), s, font=F(24, 400), fill=GRAY)
        if i < 3:
            d.polygon([(392, y + 140), (408, y + 140), (400, y + 150)], fill=LG)
        y += 152
    ctext(d, 815, '방문 일정이 확정되어야 혜택 대상이 됩니다 · 같은 연락처 1회 응모', F(23, 400), LG)
    save(im, '01_프로모션안내.jpg')

# ---------- 02 사은품 안내 ----------
def card_gift():
    im, d = card_base(900, '방문 일정 확정 고객 대상', '연말 감사 사은품')
    y = 200
    box(d, y, 150, fill=TEAL_L)
    d.rounded_rectangle((88, y + 28, 268, y + 72), radius=22, fill=TEAL)
    ctext(d, y + 31, '확정 시 모두', F(24, 700), WHITE, cx=178)
    d.text((88, y + 88), '스타벅스 톨 사이즈 음료 쿠폰', font=F(32, 800), fill=TEAL)
    y += 186
    d.text((64, y), '상품권 추첨', font=F(30, 800), fill=NAVY)
    d.text((64 + d.textlength('상품권 추첨  ', font=F(30, 800)), y + 5), '3종 · 총 35명', font=F(25, 400), fill=GRAY)
    y += 60
    gifts = [('신세계 상품권', '30만 원', '10만 원권 3장', '5명'),
             ('아웃백 상품권', '10만 원', '10만 원권 1장', '10명'),
             ('배달의민족 상품권', '5만 원', '5만 원권 1장', '20명')]
    for i, (n, amt, s, cnt) in enumerate(gifts):
        box(d, y, 104)
        num(d, 90, y + 30, i + 1, NAVY)
        d.text((158, y + 16), n, font=F(30, 700), fill=NAVY)
        d.text((158, y + 60), s, font=F(22, 400), fill=GRAY)
        f = F(32, 800); w = d.textlength(amt, font=f)
        d.text((560 - w, y + 30), amt, font=f, fill=NAVY)
        d.rounded_rectangle((590, y + 30, 710, y + 74), radius=22, fill=TEAL)
        ctext(d, y + 33, cnt, F(24, 700), WHITE, cx=650)
        y += 118
    ctext(d, 820, '1인(같은 연락처)당 1종만 당첨 · 현금 교환 불가', F(23, 400), LG)
    ctext(d, 856, '신청 시 입력한 휴대폰 번호로 모바일 교환권 발송', F(23, 400), LG)
    save(im, '02_사은품안내.jpg')

# ---------- 03 6종 무상 업그레이드 (홈페이지 이미지) ----------
def card_upgrade():
    items = [('04-', '로이유리(Low-E)', '열 손실을 줄이는 코팅'),
             ('06-', '아르곤가스', '유리 사이 단열 보완'),
             ('05-', '단열간봉', '유리 사이 열전달 감소'),
             ('01-', '윈드가드', '창 틈새 기밀성 보완'),
             ('03-', '블랙 스탠망', '시야가 선명한 방충망'),
             ('02-', '방충망 핸들', '편리한 여닫음')]
    im, d = card_base(980, '12월 창호교체 특별혜택', '6종 무상 업그레이드')
    cw, gap, x0, y0 = 216, 16, 60, 200
    for i, (p, t, s) in enumerate(items):
        cx = x0 + (i % 3) * (cw + gap); cy = y0 + (i // 3) * 360
        box(d, cy, 344, x0=cx, x1=cx + cw)
        ph = crop_to(load(web(p)), cw - 24, 220, cy=0.5)
        mask = Image.new('L', ph.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, ph.width, ph.height), radius=12, fill=255)
        im.paste(ph, (cx + 12, cy + 12), mask)
        ctext(d, cy + 248, t, F(26, 700), NAVY, cx=cx + cw / 2)
        ctext(d, cy + 290, s, F(21, 400), GRAY, cx=cx + cw / 2)
    ctext(d, 926, '적용 여부와 세부 조건은 브랜드·제품·시공 범위에 따라 다를 수 있습니다', F(22, 400), LG)
    save(im, '03_무상업그레이드6종.jpg')

# ---------- 04 상담 전 체크리스트 ----------
def card_check():
    items = [('교체할 창의 범위', '외부창 전체인지, 일부만인지'),
             ('아파트 준공 연도', '입주 연도나 건축물대장으로 확인'),
             ('지금 불편한 점', '외풍·결로·소음·잠금 불량은 사진으로'),
             ('희망 시공 시기·거주 여부', '살면서 시공하는지에 따라 일정이 달라요'),
             ('이미 받은 견적서', '사양과 추가 비용 항목까지 함께 비교')]
    im, d = card_base(1000, '미리 정리하면 견적이 정확해져요', '방문상담 전 준비할 5가지')
    y = 200
    for i, (t, s) in enumerate(items):
        box(d, y, 136)
        num(d, 90, y + 28, i + 1, TEAL if i == 4 else NAVY)
        d.text((158, y + 24), t, font=F(32, 700), fill=TEAL if i == 4 else NAVY)
        d.text((158, y + 76), s, font=F(24, 400), fill=GRAY)
        y += 152
    ctext(d, 958, '방문상담 후 시공 여부는 천천히 결정하셔도 됩니다', F(23, 400), LG)
    save(im, '04_상담전체크리스트.jpg')

# ---------- 05 로켓견적 4단계 (홈페이지 이미지) ----------
def card_rocket():
    steps = [('howto_img1', '주소 입력'), ('howto_img2', '평형 선택'),
             ('howto_img3', '교체 범위·연락처 입력'), ('howto_img4', '브랜드별 예상견적 확인')]
    im, d = card_base(980, '한 번 입력으로 6개 브랜드 비교', '로켓견적 이용 방법')
    cw, gap, x0, y0 = 332, 16, 60, 200
    for i, (p, t) in enumerate(steps):
        cx = x0 + (i % 2) * (cw + gap); cy = y0 + (i // 2) * 360
        box(d, cy, 344, x0=cx, x1=cx + cw)
        ph = flat(web(p)); ph.thumbnail((cw - 24, 262), Image.LANCZOS)
        im.paste(ph, (int(cx + (cw - ph.width) / 2), cy + 12))
        num(d, cx + 18, cy + 288, i + 1, TEAL if i == 3 else NAVY)
        d.text((cx + 74, cy + 292), t, font=F(25, 700), fill=TEAL if i == 3 else NAVY)
    ctext(d, 928, '실제 견적은 실측 환경과 유리 사양에 따라 달라질 수 있습니다', F(23, 400), LG)
    save(im, '06_로켓견적방법.jpg')

# ---------- 06 FAQ ----------
def card_faq():
    qa = [('상담만 받고 계약하지 않아도 되나요?', ['혜택은 방문 일정 확정 기준입니다.', '시공 여부는 상담 후 결정하셔도 됩니다.']),
          ('신청 후 연락을 놓치면요?', ['다른 시간대에 두 번 연락드리고,', '문자 회신으로도 일정을 확정할 수 있어요.']),
          ('추첨은 언제까지 확정해야 하나요?', ['1월 6일(수) 오후 6시까지', '방문 일정이 확정된 분이 대상입니다.'])]
    im, d = card_base(850, 'FAQ', '자주 묻는 질문')
    y = 200
    for q, a in qa:
        box(d, y, 190)
        d.text((92, y + 24), 'Q', font=F(32, 800), fill=TEAL)
        d.text((132, y + 26), q, font=F(28, 700), fill=NAVY)
        d.text((92, y + 84), 'A', font=F(32, 800), fill=LG)
        d.text((132, y + 86), a[0], font=F(24, 400), fill=GRAY)
        d.text((132, y + 122), a[1], font=F(24, 400), fill=GRAY)
        y += 210
    save(im, '05_자주묻는질문.jpg')

thumbnail(); card_promo(); card_gift(); card_upgrade(); card_check(); card_rocket(); card_faq()
print('\n'.join(sorted(os.listdir(OUT))))
