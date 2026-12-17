import glob, os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFont

# 사용: python make_imgs_inhu.py <압축해제폴더(사진이 바로 들어 있는 폴더)> <출력폴더>
P = sorted(glob.glob(sys.argv[1] + '/*.jpg'))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
# 후(781): [0]발코니끝작은창 [1]외창열림(코너) [2]거실창 [3]주방창(반투명) [4]반투명작은창 [5]수납장위창 [6]발코니외창
# 전(995): [7]주방창 [8]세탁실 [9]세탁실2 [10]수납장위창 [11]발코니쪽 [12]거실창 [13]외창열림 [14]외창얼룩 [15]발코니끝

FONT = r'C:\Windows\Fonts\NotoSansKR-VF.ttf'
def F(size, w=400):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

WHITE = (255, 255, 255); NAVY = (31, 42, 68); TEAL = (26, 127, 116); GRAY = (96, 100, 108)

def load(p):
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def crop_to(im, w, h, cy=0.5, cx=0.5):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

def thumbnail():
    # 이번 변주: 상단 사진 + 하단 네이비 단색 띠, 좌측 정렬
    im = Image.new('RGB', (800, 800), NAVY)
    im.paste(crop_to(load(P[6]), 800, 520, cy=0.38), (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 520, 800, 526), fill=TEAL)
    x = 52
    d.text((x, 552), '전주 덕진구 · KCC 창호', font=F(28, 600), fill=(150, 225, 210))
    d.text((x, 596), '인후동 현대아파트', font=F(66, 800), fill=WHITE)
    d.text((x, 680), '샷시교체 전후 기록', font=F(66, 800), fill=WHITE)
    im.save(f'{OUT}/00_썸네일.jpg', quality=92)

def photo(src, name, cy=0.45, w=800, h=1000):
    crop_to(load(src), w, h, cy=cy).save(f'{OUT}/{name}', quality=90)

def pill(d, x, y, text, bg):
    f = F(26, 700); w = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + w + 36, y + 48), radius=24, fill=bg)
    d.text((x + 18, y + 6), text, font=f, fill=WHITE)

def side_by_side(b, a, name, cyb=0.45, cya=0.45):
    # 세로 사진: 좌우 배치, 상단 좌측 둥근 라벨, 캡션 없음
    W, H = 800, 620
    im = Image.new('RGB', (W, H), WHITE)
    im.paste(crop_to(load(b), 397, H, cy=cyb), (0, 0))
    im.paste(crop_to(load(a), 397, H, cy=cya), (403, 0))
    d = ImageDraw.Draw(im)
    pill(d, 16, 16, '시공 전', GRAY); pill(d, 419, 16, '시공 후', TEAL)
    im.save(f'{OUT}/{name}', quality=90)

def stacked(b, a, name, cyb=0.5, cya=0.5):
    # 가로 사진: 위아래 배치
    W, h = 800, 470
    im = Image.new('RGB', (W, h * 2 + 6), WHITE)
    im.paste(crop_to(load(b), W, h, cy=cyb), (0, 0))
    im.paste(crop_to(load(a), W, h, cy=cya), (0, h + 6))
    d = ImageDraw.Draw(im)
    pill(d, 16, 16, '시공 전', GRAY); pill(d, 16, h + 22, '시공 후', TEAL)
    im.save(f'{OUT}/{name}', quality=90)

thumbnail()
photo(P[12], '01_시공전_거실창.jpg')
photo(P[14], '02_시공전_발코니외창_얼룩.jpg')
photo(P[7],  '03_시공전_주방쪽창.jpg')
photo(P[15], '04_시공전_발코니끝작은창.jpg')
side_by_side(P[14], P[6], '05_전후비교_발코니외창.jpg')
side_by_side(P[13], P[1], '06_전후비교_코너외창.jpg')
stacked(P[12], P[2], '07_전후비교_거실창.jpg', cyb=0.55, cya=0.5)
side_by_side(P[7], P[3], '08_전후비교_주방쪽창_반투명.jpg', cyb=0.4, cya=0.5)
stacked(P[10], P[5], '09_전후비교_수납장위창.jpg', cyb=0.4, cya=0.45)
photo(P[0],  '10_시공후_발코니끝작은창.jpg', cy=0.4)
photo(P[4],  '11_시공후_반투명작은창.jpg', w=800, h=600, cy=0.5)
print('done', len(os.listdir(OUT)))
