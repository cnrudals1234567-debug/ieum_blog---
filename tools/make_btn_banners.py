# 일러스트(232x152) → 블로그용 버튼형 배너 (800x720)
# 실행: python make_btn_banners.py <다운로드폴더> <출력폴더>
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

DEEP = (58, 40, 28); BRONZE = (122, 90, 60); GOLD1 = (214, 170, 110); GOLD2 = (176, 128, 70)

def edge_color(im):
    px = im.convert('RGB').load(); w, h = im.size
    pts = [(x, y) for x in range(0, w, 8) for y in (2, h - 3)] + [(x, y) for y in range(0, h, 8) for x in (2, w - 3)]
    n = len(pts); return tuple(sum(px[p][i] for p in pts) // n for i in range(3))

def ctext(d, y, text, font, fill, W=800):
    d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)

def make(src, sub, title, btn, name):
    art = Image.open(os.path.join(SRC, src)).convert('RGB')
    bg = edge_color(art)
    W, H = 800, 720
    # 배경: 가장자리색 → 아래로 살짝 밝게
    canvas = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(canvas)
    light = tuple(min(255, c + 14) for c in bg)
    for y in range(H):
        t = y / H; d.line((0, y, W, y), fill=tuple(int(bg[i] * (1 - t) + light[i] * t) for i in range(3)))
    # 일러스트 2.4배 + 가장자리 페더
    s = 2.4
    big = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    big = ImageEnhance.Sharpness(big).enhance(1.3)
    m = Image.new('L', big.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((28, 20, big.width - 28, big.height - 20), radius=60, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(22))
    canvas.paste(big, ((W - big.width) // 2, 24), m)
    d = ImageDraw.Draw(canvas)
    y = 24 + big.height + 6
    ctext(d, y, sub, F(26, 500), BRONZE)
    ctext(d, y + 44, title, F(54, 800), DEEP)
    # 버튼
    bf = F(32, 800); tw = d.textlength(btn + '  ›', font=bf)
    bw, bh = tw + 110, 84; bx = (W - bw) / 2; by = y + 140
    sh = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((bx, by + 8, bx + bw, by + bh + 8), radius=bh // 2, fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(Image.new('RGB', (W, H), (150, 105, 60)), (0, 0), sh)
    grad = Image.new('RGB', (int(bw), bh)); gd = ImageDraw.Draw(grad)
    for yy in range(bh):
        t = yy / bh; gd.line((0, yy, bw, yy), fill=tuple(int(GOLD1[i] * (1 - t) + GOLD2[i] * t) for i in range(3)))
    bm = Image.new('L', grad.size, 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=255)
    canvas.paste(grad, (int(bx), by), bm)
    d = ImageDraw.Draw(canvas)
    d.text(((W - tw) / 2, by + (bh - 32) / 2 - 7), btn + '  ›', font=bf, fill=(255, 255, 255))
    canvas.save(os.path.join(OUT, name), quality=93); print(name)

make('다운로드 (2).png', '방문 일정 확정 시 스타벅스 쿠폰 + 상품권 추첨', '연말 감사 사은품', '사은품 혜택 바로가기', '버튼_사은품혜택바로가기.jpg')
make('다운로드 (1).png', '목돈 부담 없이 우리 집 창호 교체', '60개월 무이자 할부', '할부 혜택 알아보기', '버튼_60개월무이자.jpg')
make('다운로드.png', '한 번 입력으로 6개 브랜드 예상견적 비교', '무료 로켓견적', '로켓견적 신청하기', '버튼_로켓견적신청하기.jpg')
