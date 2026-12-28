import glob, os, sys, subprocess, tempfile, pathlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter

# 사용: python make_imgs_sinchang.py <압축해제폴더> <출력폴더>
# 사진은 Pillow로 보정하고, 글자가 들어가는 이미지는 HTML을 크롬으로 찍는다(2배 해상도).
SRC = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(glob.escape(OUT) + '/*.jpg'): os.remove(f)
TMP = tempfile.mkdtemp()
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
K = 3000 / 975  # 좌표는 975x1300 미리보기 기준

def load(k):
    p = [p for p in glob.glob(f'{SRC}/*.jpg') if k in os.path.basename(p)][0]
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB')

def grade(im, lift=0.5, warm=1.0):
    """역광으로 어두운 실내만 밝힌다. 밝은 창밖은 거의 그대로 둔다."""
    a = np.asarray(im, dtype=np.float32) / 255
    s = im.convert('L').resize((im.width // 12, im.height // 12)).filter(ImageFilter.GaussianBlur(7)).resize(im.size, Image.BICUBIC)
    m = np.asarray(s, dtype=np.float32)[..., None] / 255
    gamma = 1 - lift * np.clip(1 - m / 0.62, 0, 1) ** 0.8
    a = np.power(np.clip(a, 1e-4, 1), gamma)
    a *= np.array([1 + 0.02 * warm, 1.0, 1 - 0.02 * warm], dtype=np.float32)
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * 1.08
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))

B1, B2 = grade(load('시공전-1'), 0.3), grade(load('시공전-2'), 0.3)
A1, A2 = grade(load('시공후-1'), 0.55, 1.4), grade(load('시공후-2'), 0.5, 1.4)

def crop(im, b, w, h):
    im = im.crop([int(v * K) for v in b])
    return ImageOps.fit(im, (w, h), Image.LANCZOS)
def tmp(im, n):
    p = os.path.join(TMP, n + '.jpg'); im.save(p, quality=95); return pathlib.Path(p).as_uri()
def save(im, n): im.save(f'{OUT}/{n}.jpg', quality=90)

CSS = '''*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Pretendard;color:#1d2430;background:#fff;width:800px;overflow:hidden;letter-spacing:-.025em;word-break:keep-all}
img{display:block;object-fit:cover}'''
def shot(html, h, n):
    src = os.path.join(TMP, 'p.html'); png = os.path.join(TMP, 'p.png')
    open(src, 'w', encoding='utf-8').write(f'<meta charset=utf-8><style>{CSS} body{{height:{h}px}}</style>{html}')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    f'--user-data-dir={TMP}/prof', '--force-device-scale-factor=2', f'--window-size=800,{h + 200}',
                    f'--screenshot={png}', pathlib.Path(src).as_uri()], check=True, capture_output=True)
    Image.open(png).convert('RGB').crop((0, 0, 1600, h * 2)).save(f'{OUT}/{n}.jpg', quality=92)

# 00 썸네일: 시공 후 사진 전면 + 반투명 어두운 막 + 가운데 정렬
t = tmp(crop(A1, (218, 440, 803, 1025), 1600, 1600), 't')
shot(f'''<div style="position:relative;width:800px;height:800px"><img src="{t}" width=800 height=800>
<div style="position:absolute;inset:0;background:rgba(12,17,26,.56)"></div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff">
<div style="font-size:32px;font-weight:500;color:#e6eaf0">아산 신창 대주아파트 · KCC 창호</div>
<div style="font-size:84px;font-weight:800;line-height:1.22;margin-top:20px;letter-spacing:-.045em">전망 좋은 발코니<br>창은 어떻게 나눌까?</div></div></div>''', 800, '00_썸네일')

# 현장 사진
save(crop(B1, (497, 330, 975, 927), 1440, 1800), '01_시공전_갈색창')
save(crop(B2, (165, 60, 672, 694), 1600, 2000), '02_시공전_발코니')

save(crop(A2, (395, 230, 975, 955), 1600, 2000), '05_시공후_흰색창')

# 잠금장치
h1 = tmp(crop(B1, (605, 720, 735, 912), 796, 1176), 'h1'); h2 = tmp(crop(A2, (565, 620, 695, 812), 796, 1176), 'h2')
shot(f'''<div style="display:flex;gap:4px"><div><img src="{h1}" width=398 height=588><p style="padding:18px 20px;font-size:27px;font-weight:500;color:#6a7382">전. 돌려서 거는 고리</p></div>
<div><img src="{h2}" width=398 height=588><p style="padding:18px 20px;font-size:27px;font-weight:600">후. 길게 잡는 손잡이</p></div></div>''', 660, '06_잠금장치_전후')

save(crop(A1, (0, 425, 975, 1021), 1600, 978), '03_시공후_세칸창')

# 창 나누는 방식 비교
v = tmp(crop(A1, (305, 592, 643, 734), 1424, 598), 'v')
def win(cols):
    p = ''.join(f'<i style="flex:{c};border:9px solid #f7f7f5;outline:1px solid #c3c7cd;outline-offset:-1px"></i>' for c in cols)
    return f'<div style="position:relative;width:712px;height:300px;background:url({v}) center/cover;border:11px solid #f7f7f5;outline:1px solid #c3c7cd;display:flex">{p}</div>'
shot(f'''<div style="padding:44px"><p style="font-size:30px;font-weight:700;margin-bottom:18px">가운데를 넓게 나눈 창</p>{win([1,2.1,1])}
<p style="font-size:30px;font-weight:700;margin:44px 0 18px">똑같이 셋으로 나눈 창</p>{win([1,1,1])}
<p style="font-size:23px;color:#6a7382;margin-top:26px">비교를 위해 그린 그림입니다. 실제 비율은 창 크기에 따라 달라집니다.</p></div>''', 910, '04_창나눔_비교')


print('done', len(os.listdir(OUT)))
