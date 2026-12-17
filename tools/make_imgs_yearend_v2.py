# 연말 감사 프로모션 v2 (다른 블로그 재발행용) - 1차 버전(make_imgs_yearend.py)과 이미지 소스·톤 모두 다르게
# 톤: 미드나잇 네이비 · 크랜베리 · 스노우 화이트 · 소프트 골드
# 실행: python make_imgs_yearend_v2.py <소스폴더(_src_연말프로모션_v2)> <출력폴더>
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

NAVY = (22, 33, 58); NAVY2 = (34, 50, 86); RED = (178, 44, 58); RED2 = (214, 92, 100)
SNOW = (247, 248, 250); GOLD = (214, 178, 110); INK = (30, 34, 44); GRAY = (112, 118, 130)
LINE = (222, 226, 233); WHITE = (255, 255, 255); MIST = (232, 237, 245)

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

def rmask(size, r):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=r, fill=255)
    return m

def vgrad(im, y0, y1, color, a0, a1):
    ov = Image.new('RGBA', im.size, color + (0,)); d = ImageDraw.Draw(ov)
    for y in range(im.height):
        t = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        d.line((0, y, im.width, y), fill=color + (int(a0 + (a1 - a0) * t),))
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')

def ctext(d, y, text, font, fill, cx=400):
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)

def snow(d, pts, color=WHITE):
    for x, y, r in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)

def header(d, W, kicker, title, sub=None, dark=False):
    ctext(d, 64, kicker, F(22, 700), RED2 if dark else RED, cx=W / 2)
    ctext(d, 100, title, F(50, 800), SNOW if dark else NAVY, cx=W / 2)
    if sub: ctext(d, 176, sub, F(24, 400), (200, 208, 222) if dark else GRAY, cx=W / 2)

def save(im, name):
    im.save(f'{OUT}/{name}', quality=92); print(name)

# ---------- 00 썸네일: 프로모션형 (기간 연장 배지 + 혜택 박스 + 날짜 띠) ----------
def gift_box(d, cx, cy, s, body, ribbon):
    d.rounded_rectangle((cx - s, cy - s * .55, cx + s, cy + s), radius=6, fill=body)
    d.rounded_rectangle((cx - s * 1.12, cy - s * .9, cx + s * 1.12, cy - s * .45), radius=6, fill=body)
    d.rectangle((cx - s * .16, cy - s * .9, cx + s * .16, cy + s), fill=ribbon)
    d.ellipse((cx - s * .75, cy - s * 1.45, cx - s * .05, cy - s * .85), outline=ribbon, width=max(3, int(s * .14)))
    d.ellipse((cx + s * .05, cy - s * 1.45, cx + s * .75, cy - s * .85), outline=ribbon, width=max(3, int(s * .14)))

def thumbnail():
    im = crop_to(load(src('review_1717')), 800, 800, cy=0.4).filter(ImageFilter.GaussianBlur(3))
    im = ImageEnhance.Brightness(im).enhance(0.4)
    im = vgrad(im, 0, 800, NAVY, 150, 225)
    d = ImageDraw.Draw(im)
    snow(d, [(70, 60, 4), (140, 120, 3), (730, 70, 4), (690, 150, 3), (50, 250, 2), (760, 270, 2), (380, 40, 2)])
    # 기간 연장 배지 (기울인 스탬프)
    st = Image.new('RGBA', (250, 84), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((0, 0, 249, 83), radius=42, fill=GOLD + (255,))
    sd.text((125 - sd.textlength('1월 말까지 연장!', font=F(30, 800)) / 2, 18), '1월 말까지 연장!', font=F(30, 800), fill=NAVY)
    st = st.rotate(8, expand=True, resample=Image.BICUBIC)
    im.paste(st, (510, 46), st); d = ImageDraw.Draw(im)
    gift_box(d, 400, 150, 44, RED, GOLD)
    ctext(d, 222, '창호마스터 이음 연말 감사 이벤트', F(30, 700), GOLD)
    ctext(d, 272, '샷시 방문상담만 해도', F(70, 800), WHITE)
    ctext(d, 362, '선물 드려요', F(84, 800), WHITE)
    # 혜택 박스 2개
    boxes = [('방문 날짜 확정 시', '스타벅스 쿠폰', '전원 증정'), ('추첨 이벤트', '상품권 35명', '최대 30만 원')]
    for i, (k, t, sub) in enumerate(boxes):
        x = 70 + i * 340
        d.rounded_rectangle((x, 490, x + 320, 640), radius=22, fill=SNOW)
        ctext(d, 506, k, F(22, 600), GRAY, cx=x + 160)
        ctext(d, 538, t, F(38, 800), NAVY, cx=x + 160)
        f = F(22, 800); w = d.textlength(sub, font=f)
        d.rounded_rectangle((x + 160 - w / 2 - 16, 594, x + 160 + w / 2 + 16, 628), radius=17, fill=RED)
        ctext(d, 597, sub, f, WHITE, cx=x + 160)
    # 날짜 띠
    d.rectangle((0, 680, 800, 800), fill=RED)
    ctext(d, 700, '응모 기간', F(24, 600), (255, 220, 222))
    ctext(d, 734, '2026. 12. 8 ~ 2027. 1. 31', F(40, 800), WHITE)
    save(im, '00_썸네일.jpg')

# ---------- 01 응모 일정 타임라인 ----------
def schedule():
    W, H = 800, 980
    im = Image.new('RGB', (W, H), SNOW)
    top = crop_to(load(src('prod-jh-bg')), W, 330, cx=0.5, cy=0.45)
    top = vgrad(top, 0, 330, NAVY, 150, 235)
    im.paste(top, (0, 0)); d = ImageDraw.Draw(im)
    snow(d, [(90, 60, 4), (160, 110, 2), (700, 70, 3), (740, 160, 2), (620, 40, 2)])
    ctext(d, 70, 'SCHEDULE', F(22, 700), RED2)
    ctext(d, 108, '연말 감사 이벤트 일정', F(54, 800), SNOW)
    ctext(d, 192, '창호마스터 이음 · 무료 방문상담 신청 고객 대상', F(24, 400), (205, 212, 226))
    rows = [('12.08', '화', '이벤트 시작', '무료 방문상담 신청 접수 시작'),
            ('01.31', '일', '응모 마감', '기간 연장 · 밤 11시 59분까지'),
            ('02.04', '목', '당첨 발표', '오후 2시 발표 · 개별 안내'),
            ('02.05', '금', '사은품 발송', '모바일 교환권 순차 발송')]
    y = 370
    d.line((150, y + 60, 150, y + 3 * 140 + 60), fill=LINE, width=4)
    for i, (dt, dw, t, s) in enumerate(rows):
        hi = i == 1
        d.ellipse((128, y + 38, 172, y + 82), fill=RED if hi else NAVY)
        d.ellipse((140, y + 50, 160, y + 70), fill=WHITE)
        d.text((210, y + 16), dt, font=F(48, 800), fill=RED if hi else NAVY)
        d.text((212, y + 78), f'{dw}요일', font=F(22, 500), fill=GRAY)
        d.rounded_rectangle((380, y + 10, 740, y + 110), radius=18, fill=WHITE, outline=RED if hi else LINE, width=2)
        d.text((406, y + 24), t, font=F(32, 800), fill=INK)
        d.text((406, y + 70), s, font=F(22, 400), fill=GRAY)
        y += 140
    ctext(d, 935, '같은 연락처는 한 번만 응모할 수 있어요', F(22, 500), GRAY)
    save(im, '01_이벤트일정.jpg')

# ---------- 02 참여 흐름 (가로 3단 + 연락 놓쳤을 때) ----------
def flow():
    W, H = 800, 1180
    im = Image.new('RGB', (W, H), NAVY)
    ph = crop_to(load(src('bg_about')), W, 300, cy=0.45)
    ph = vgrad(ph, 120, 300, NAVY, 0, 255)
    im.paste(ph, (0, 880)); d = ImageDraw.Draw(im)
    d.text((50, 1110), '방문 날짜가 정해지면 담당자가 직접 찾아가 창을 재 봅니다', font=F(24, 600), fill=SNOW)
    snow(d, [(70, 50, 3), (120, 140, 2), (720, 60, 4), (760, 130, 2), (680, 170, 2)])
    header(d, W, 'HOW TO', '혜택은 이 순서로 받아요', '신청만으로는 부족하고, 방문 일정 확정이 기준입니다', dark=True)
    steps = [('1', '상담 신청', '연락처·주소\n남기기'), ('2', '담당자 연락', '전화 또는\n문자 안내'), ('3', '일정 확정', '방문 날짜\n정하기')]
    x0, cw, gap, y = 50, 220, 20, 250
    for i, (n, t, s) in enumerate(steps):
        x = x0 + i * (cw + gap); hi = i == 2
        d.rounded_rectangle((x, y, x + cw, y + 300), radius=22, fill=RED if hi else NAVY2)
        d.ellipse((x + cw / 2 - 36, y + 30, x + cw / 2 + 36, y + 102), fill=WHITE)
        ctext(d, y + 40, n, F(40, 800), RED if hi else NAVY, cx=x + cw / 2)
        ctext(d, y + 128, t, F(32, 800), WHITE, cx=x + cw / 2)
        for j, line in enumerate(s.split('\n')):
            ctext(d, y + 186 + j * 36, line, F(24, 400), (226, 230, 240), cx=x + cw / 2)
        if i < 2:
            ax = x + cw + gap / 2
            d.polygon([(ax - 6, y + 140), (ax + 8, y + 150), (ax - 6, y + 160)], fill=GOLD)
    d.rounded_rectangle((50, 600, 750, 840), radius=22, fill=SNOW)
    d.text((86, 628), '전화를 놓쳤다면?', font=F(30, 800), fill=RED)
    lines = ['서로 다른 시간대에 두 번 연락드리고,', '문자로 회신 기한을 안내해 드려요.', '기한 안에 문자로 답하셔도 일정 확정이 됩니다.']
    for j, l in enumerate(lines):
        d.text((86, 684 + j * 44), l, font=F(25, 400), fill=INK)
    save(im, '02_참여순서.jpg')

# ---------- 03 사은품: 쿠폰 티켓형 ----------
def ticket(im, d, y, h, left_color, left_lines, right_title, right_sub, badge):
    x0, x1, split = 60, 740, 290
    d.rounded_rectangle((x0, y, x1, y + h), radius=20, fill=WHITE)
    d.rounded_rectangle((x0, y, split, y + h), radius=20, fill=left_color)
    d.rectangle((split - 20, y, split, y + h), fill=left_color)
    for cy in (y, y + h):
        d.ellipse((split - 16, cy - 16, split + 16, cy + 16), fill=MIST)
    for yy in range(y + 24, y + h - 16, 18):
        d.line((split, yy, split, yy + 8), fill=LINE, width=2)
    for j, (t, f, c) in enumerate(left_lines):
        ctext(d, y + h / 2 - 44 + j * 52, t, f, c, cx=(x0 + split) / 2)
    d.text((split + 34, y + h / 2 - 46), right_title, font=F(32, 800), fill=INK)
    d.text((split + 34, y + h / 2 + 6), right_sub, font=F(23, 400), fill=GRAY)
    f = F(24, 800); w = d.textlength(badge, font=f)
    d.rounded_rectangle((x1 - w - 56, y + 20, x1 - 20, y + 62), radius=21, fill=NAVY)
    d.text((x1 - w - 38, y + 25), badge, font=f, fill=GOLD)

def gifts():
    W, H = 800, 1120
    im = Image.new('RGB', (W, H), MIST); d = ImageDraw.Draw(im)
    header(d, W, 'GIFT', '연말 감사 사은품', '방문 일정을 확정하신 분께 드립니다')
    ticket(im, d, 240, 170, RED, [('모두', F(26, 600), (255, 225, 225)), ('증정', F(42, 800), WHITE)],
           '스타벅스 음료 쿠폰', '톨 사이즈 1잔 · 일정 확정 고객 전원', '전원')
    ctext(d, 450, '+ 상품권 추첨 3종 · 총 35명', F(30, 800), NAVY)
    rows = [('30만 원', '신세계 상품권', '10만 원권 3장', '5명'),
            ('10만 원', '아웃백 상품권', '1인 10만 원', '10명'),
            ('5만 원', '배달의민족 상품권', '1인 5만 원', '20명')]
    y = 510
    for amt, n, s, cnt in rows:
        ticket(im, d, y, 150, NAVY, [('1인', F(22, 500), (190, 200, 220)), (amt, F(40, 800), GOLD)], n, s, cnt)
        y += 172
    ctext(d, 1040, '한 분(같은 연락처)당 한 가지만 당첨 · 2월 5일부터 순차 발송', F(22, 400), GRAY)
    save(im, '03_사은품.jpg')

# ---------- 04 6종 무상 업그레이드: 유리 단면 도식 + 목록 ----------
def upgrade():
    W, H = 800, 1060
    im = Image.new('RGB', (W, H), SNOW); d = ImageDraw.Draw(im)
    header(d, W, '12월 계약 혜택', '6종 무상 업그레이드', '창 안쪽부터 방충망까지, 어디에 들어가는지 볼까요?')
    # 실제 창호 단면 이미지 (홈페이지 제품 소개)
    d.rounded_rectangle((60, 240, 740, 590), radius=24, fill=WHITE, outline=LINE, width=2)
    sec = load(src('prod-kcc-1')); sec = crop_to(sec, 300, 240)
    bgm = sec.convert('L').point(lambda v: 0 if v < 25 else 255)
    im.paste(sec, (90, 290), bgm)
    f = F(22, 700)
    def tag(x, y, t, c):
        w = d.textlength(t, font=f)
        d.rounded_rectangle((x, y, x + w + 24, y + 38), radius=19, fill=c)
        d.text((x + 12, y + 5), t, font=f, fill=WHITE)
    for k, (t, c) in enumerate([('① 로이유리', NAVY), ('② 아르곤가스', NAVY), ('③ 단열간봉', NAVY), ('④ 윈드가드', RED)]):
        tag(450, 280 + k * 66, t, c)
    d.text((450, 552), '⑤⑥ 방충망 2종 추가', font=F(22, 700), fill=GRAY)
    d.line((400, 270, 400, 570), fill=LINE, width=2)
    items = [('① 로이유리', '코팅으로 열이 빠져나가는 것을 줄임'),
             ('② 아르곤가스', '유리 사이 공간의 단열 보완'),
             ('③ 단열간봉', '유리 가장자리로 새는 열을 줄임'),
             ('④ 윈드가드', '창 틈새로 드는 바람 보완'),
             ('⑤ 블랙 스탠망', '바깥 풍경이 선명한 방충망'),
             ('⑥ 방충망 핸들', '방충망을 가볍게 여닫음')]
    y = 620
    for i, (t, s) in enumerate(items):
        x = 60 + (i % 2) * 350; yy = y + (i // 2) * 120
        d.rounded_rectangle((x, yy, x + 330, yy + 104), radius=16, fill=WHITE, outline=LINE, width=2)
        d.text((x + 22, yy + 16), t, font=F(27, 800), fill=RED if i == 3 else NAVY)
        d.text((x + 22, yy + 60), s, font=F(19, 400), fill=GRAY)
    ctext(d, 1000, '단면은 예시 이미지 · 적용 조건은 브랜드·제품·시공 범위에 따라 다릅니다', F(20, 400), GRAY)
    save(im, '04_무상업그레이드.jpg')

# ---------- 05 시공 후 거실창 ----------
def living():
    im = crop_to(load(src('review_1707')), 800, 1000, cy=0.45)
    im = vgrad(im, 760, 1000, NAVY, 0, 230)
    d = ImageDraw.Draw(im)
    d.text((48, 880), '창이 많은 집이라면', font=F(30, 700), fill=WHITE)
    d.text((48, 926), '가장 불편한 창부터 견적을 나눠 보세요', font=F(30, 700), fill=WHITE)
    save(im, '05_거실창.jpg')

# ---------- 06 상담 전 체크 4가지 ----------
def checklist():
    W, H = 800, 1000
    bg = crop_to(load(src('review_1673')), W, H, cy=0.4).filter(ImageFilter.GaussianBlur(4))
    bg = ImageEnhance.Brightness(bg).enhance(0.5)
    d = ImageDraw.Draw(bg)
    card = Image.new('RGB', (680, 820), SNOW); bg.paste(card, (60, 90), rmask(card.size, 28))
    ctext(d, 136, 'CHECK', F(22, 700), RED)
    ctext(d, 172, '방문 날 미리 정할 4가지', F(44, 800), NAVY)
    d.line((370, 246, 430, 246), fill=RED, width=4)
    items = [('방문 가능한 시간대', '창이 잘 보이는 낮 시간이 편해요'),
             ('문자 받을 번호', '일정 안내·교환권이 같은 번호로'),
             ('함께 들을 가족', '결정하실 분과 같이 들으면 한 번에'),
             ('가장 신경 쓰이는 창', '1~2곳부터 보면 순서가 잡혀요')]
    y = 290
    for i, (t, s) in enumerate(items):
        d.rounded_rectangle((100, y, 700, y + 130), radius=18, fill=WHITE, outline=LINE, width=2)
        d.rounded_rectangle((126, y + 38, 180, y + 92), radius=12, outline=RED, width=3)
        d.line((138, y + 64, 151, y + 78), fill=RED, width=5); d.line((151, y + 78, 170, y + 50), fill=RED, width=5)
        d.text((204, y + 26), t, font=F(32, 800), fill=INK)
        d.text((204, y + 78), s, font=F(23, 400), fill=GRAY)
        y += 148
    ctext(d, 870, '전부 한 번에 바꾸지 않아도 괜찮아요', F(22, 500), GRAY)
    save(bg, '06_상담전체크.jpg')

# ---------- 07 로켓견적 3단계 (홈페이지 화면) ----------
def rocket():
    W, H = 800, 940
    im = Image.new('RGB', (W, H), MIST); d = ImageDraw.Draw(im)
    header(d, W, 'BEFORE VISIT', '방문 전, 예상가부터 보고 싶다면', 'ieumwindow.kr 로켓견적 · 6개 브랜드 예상가 비교')
    shots = [('howto_img2', '① 평형 선택'), ('howto_img3', '② 교체 범위 선택'), ('howto_img4', '③ 브랜드별 예상가')]
    d.rounded_rectangle((40, 250, 760, 800), radius=24, fill=WHITE)
    for i, (p, cap) in enumerate(shots):
        s = load(src(p)); s = crop_to(s, 400, 400)
        s = s.resize((214, 214), Image.LANCZOS)
        x = 62 + i * 230
        im.paste(s, (x, 300), rmask(s.size, 14))
        ctext(d, 540, cap, F(24, 800), NAVY, cx=x + 107)
    lines = ['주소를 넣고 평형과 교체 범위만 고르면', '같은 조건으로 6개 브랜드 예상가가 나란히 나와요.']
    for j, l in enumerate(lines):
        ctext(d, 620 + j * 48, l, F(26, 500), INK)
    ctext(d, 840, '예상가는 참고용이며, 최종 금액은 방문 실측 후 확정됩니다', F(21, 400), GRAY)
    save(im, '07_로켓견적.jpg')

# ---------- 08 전국 상담·시공 (지도 + 숫자) ----------
def nationwide():
    W, H = 800, 900
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    header(d, W, 'CHANGHO MASTER IEUM', '전국 권역별로 상담해요', '지역 담당자가 상담과 시공 일정을 안내해 드립니다', dark=True)
    raw = Image.open(src('map_pc')).convert('RGBA')
    raw.thumbnail((470, 420), Image.LANCZOS)
    im.paste(raw, (40 + (470 - raw.width) // 2, 255), raw)
    stats = [('6개', '브랜드 비교'), ('15년+', '평균 시공 경력'), ('20년', 'A/S 최대 관리')]
    y = 270
    for v, t in stats:
        d.rounded_rectangle((540, y, 760, y + 150), radius=18, fill=NAVY2)
        ctext(d, y + 22, v, F(48, 800), GOLD, cx=650)
        ctext(d, y + 98, t, F(22, 500), (210, 218, 232), cx=650)
        y += 170
    ctext(d, 820, '창호마스터 이음 · 1522-0424', F(28, 700), SNOW)
    save(im, '11_전국상담.jpg')

# ---------- 현장 모음 (시공후기 사진 6장) ----------
def gallery():
    W, H = 800, 1120
    im = Image.new('RGB', (W, H), SNOW); d = ImageDraw.Draw(im)
    header(d, W, 'REAL HOMES', '이음이 다녀온 집들', '이음 홈페이지 시공후기에 올라온 현장 사진')
    ps = ['review_1685', 'review_1659', 'review_1651', 'review_1672', 'review_1702', 'review_1708']
    cw, ch, gap = 220, 300, 20
    for i, p in enumerate(ps):
        x = 60 + (i % 3) * (cw + gap); y = 250 + (i // 3) * (ch + gap)
        ph = crop_to(load(src(p)), cw, ch, cy=0.45)
        im.paste(ph, (x, y), rmask(ph.size, 16))
    d.rounded_rectangle((60, 900, 740, 1040), radius=20, fill=NAVY)
    ctext(d, 924, '거실 통창부터 작은 방 창까지', F(30, 800), SNOW)
    ctext(d, 976, '집마다 창이 달라서, 방문 실측부터 시작합니다', F(24, 400), (205, 212, 226))
    save(im, '10_시공현장모음.jpg')

# ---------- 6개 브랜드 ----------
def brands():
    W, H = 800, 1080
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    header(d, W, 'BRAND', '6개 브랜드, 한 자리에서 비교', '우리 집에 맞는 브랜드를 같이 골라 드려요', dark=True)
    bs = [('prod-lx-bg', 'LX Z:IN'), ('prod-kcc-bg1', 'KCC'), ('prod-hugreen-1', '휴그린'),
          ('prod-homecc-bg', '홈씨씨'), ('prod-hanssem-bg', '한샘'), ('prod-jh-bg', '재현')]
    cw, ch, gap = 330, 230, 20
    for i, (p, n) in enumerate(bs):
        x = 60 + (i % 2) * (cw + gap); y = 240 + (i // 2) * (ch + gap)
        ph = crop_to(load(src(p)), cw, ch, cy=0.5)
        if p == 'prod-hugreen-1':
            ph = Image.new('RGB', (cw, ch), WHITE); sec = load(src(p)); sec.thumbnail((cw, ch - 40))
            m = sec.convert('L').point(lambda v: 0 if v < 25 else 255)
            ph.paste(sec, ((cw - sec.width) // 2, 10), m)
        ph = vgrad(ph, ch - 90, ch, NAVY, 0, 220)
        im.paste(ph, (x, y), rmask(ph.size, 18))
        d.text((x + 20, y + ch - 52), n, font=F(30, 800), fill=WHITE)
    ctext(d, 1010, '브랜드별 사진은 이음 홈페이지 제품 소개 이미지입니다', F(20, 400), (180, 190, 210))
    save(im, '08_6개브랜드.jpg')

# ---------- 직영 시공팀 ----------
def team():
    W, H = 800, 900
    im = crop_to(load(src('bg_about')), W, H, cx=0.5)
    im = vgrad(im, 450, 900, NAVY, 0, 245)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 600, 230, 646), radius=23, fill=RED)
    d.text((72, 605), '직접 방문 실측', font=F(24, 700), fill=WHITE)
    d.text((50, 670), '평균 15년 넘게 창을 다뤄 온', font=F(40, 800), fill=WHITE)
    d.text((50, 724), '기술자가 직접 찾아갑니다', font=F(40, 800), fill=WHITE)
    d.text((50, 800), '시공 뒤에도 최대 20년까지 A/S를 맡아요', font=F(26, 400), fill=(215, 222, 235))
    save(im, '09_직영시공팀.jpg')

thumbnail(); schedule(); flow(); gifts(); upgrade(); living(); checklist(); rocket(); brands(); team(); gallery(); nationwide()
