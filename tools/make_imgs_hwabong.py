import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sorted(glob.glob(sys.argv[1] + '/*/*.jpg'))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# [0]보양+철거자재 [1]보양+사다리 [2]다용도실 전 [3]방범창 창 전 [4]방 방범창 전
# [5]발코니 후(세로) [6]확장발코니 후 [7]방 3분할 후(파노라마)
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
    im = crop_to(load(P[6]), 800, 800, cy=0.4).filter(ImageFilter.GaussianBlur(2.5))
    im = ImageEnhance.Brightness(im).enhance(0.42)
    d = ImageDraw.Draw(im)
    tag = '울산 북구 화봉동 · 저층 세대'; tf = F(28, 600)
    tw = d.textlength(tag, font=tf); px = 26
    x0 = (800 - tw) / 2 - px
    d.rounded_rectangle((x0, 222, 800 - x0, 270), radius=24, outline=WHITE, width=2)
    ctext(d, 226, tag, tf, WHITE)
    big = F(84, 800)
    ctext(d, 300, '효성삼환아파트', big, WHITE)
    ctext(d, 405, '샷시교체 후기', big, WHITE)
    d.line((370, 532, 430, 532), fill=WHITE, width=3)
    ctext(d, 555, '방범창 있는 저층 집, KCC 창으로', F(36, 400), WHITE)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

def photo(src, name, w=800, h=1000, cy=0.45):
    crop_to(load(src), w, h, cy=cy).save(f'{OUT}/{name}', quality=90)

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

def card_options():
    rows = [('유지', '벽에 따로 고정, 녹·흔들림 없음', '새 창 설치·외부 실리콘에 방해되는지'),
            ('재설치', '창틀에 붙어 있지만 상태 양호', '재설치 비용, 나사 구멍 보수'),
            ('새로 교체', '녹이 슬었거나 흔들림', '소재와 안에서 열 수 있는지'),
            ('철거만', '방범창이 꼭 필요 없을 때', '잠금장치·방충망으로 보완')]
    im, d = card_base(820, '샷시 바꿀 때 방범창은', '방범창 처리 4가지 방법')
    y = 200
    for i, (k, t, s) in enumerate(rows):
        box(d, y, 130)
        c = TEAL if i == 2 else NAVY
        d.rounded_rectangle((84, y + 26, 214, y + 72), radius=12, fill=c)
        kf = F(25, 700); kw = d.textlength(k, font=kf)
        d.text((149 - kw / 2, y + 31), k, font=kf, fill=WHITE)
        d.text((240, y + 24), t, font=F(28, 700), fill=c)
        d.text((240, y + 76), '확인: ' + s, font=F(23, 400), fill=GRAY)
        y += 146
    ctext(d, 776, '실측 때 방범창 고정 위치를 같이 보면 정하기 쉽습니다', F(23, 400), LG)
    im.save(f'{OUT}/09_방범창처리방법.jpg', quality=92)

def card_check():
    items = [('방범창 고정 위치', '기존 창틀에 붙었는지, 벽에 따로 고정됐는지'),
             ('유지·재설치·교체 선택', '녹과 흔들림을 보고 미리 정하기'),
             ('안에서 열 수 있는지', '비상시 탈출할 창 하나는 남겨 두기'),
             ('잠금장치·유리·방충망', '보조 잠금, 반투명 유리, 촘촘한 방충망'),
             ('견적서 방범창 항목', '철거·재설치·교체 비용 포함 여부')]
    im, d = card_base(1000, '상담 때 꼭 물어보세요', '저층 샷시교체 체크 5가지')
    y = 200
    for i, (t, s) in enumerate(items):
        box(d, y, 136)
        num(d, 90, y + 28, i + 1, TEAL if i == 4 else NAVY)
        d.text((158, y + 24), t, font=F(32, 700), fill=TEAL if i == 4 else NAVY)
        d.text((158, y + 76), s, font=F(24, 400), fill=GRAY)
        y += 152
    ctext(d, 958, '방범창까지 같이 봐 주는 업체가 믿을 만합니다', F(23, 400), LG)
    im.save(f'{OUT}/07_체크5가지.jpg', quality=92)

def card_faq():
    qa = [('방범창 작업도 견적에 포함되나요?', ['업체마다 다릅니다. 철거·재설치·교체 중', '어떤 작업이 들어갔는지 견적서에서 확인하세요.']),
          ('살면서 샷시를 바꿔도 되나요?', ['가구를 보양하고 방마다 순서대로 작업해', '대부분 하루 안에 끝납니다.'])]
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
photo(P[3], '01_시공전_방범창있는창.jpg')
photo(P[4], '02_시공전_작은방창.jpg')
photo(P[2], '03_시공전_다용도실창.jpg')
photo(P[0], '04_시공중_실내보양.jpg')
photo(P[1], '05_시공중_철거작업.jpg')
photo(P[5], '06_시공후_발코니창.jpg', cy=0.4)
photo(P[6], '07_시공후_확장발코니.jpg', cy=0.4)
photo(P[7], '08_시공후_방창.jpg', h=560, cy=0.5)
card_options()
card_faq()
print('\n'.join(sorted(os.listdir(OUT))))
