"""원고(초안)와 발행본을 AI 브리핑 인용 글 기준으로 점검한다. 기준: CLAUDE.md 4-2
사용: python tools/check_manuscript.py "<[작성용]_X_본문.txt 경로>" [발행 글번호] [블로그ID=ieum_blog1]
글번호를 넣으면 발행하면서 표·링크·지도가 빠지거나 늘었는지도 비교한다.
"""
import re, sys, html, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
NUM = r'\d[\d,.]*\s?(?:만\s?원|원|mm|cm|평|년|시간|일|%|℃|도|등급|개|곳|칸|장|층)'
PROMO = ['공장직영', '공장 직영', '60개월', '원데이']
t = open(sys.argv[1], encoding='utf-8').read()
body = t.split('──────────────────────────────────────')[1]
tag = lambda k: len(re.findall(r'(?m)^\[%s\]' % k, body))
plain = re.sub(r'(?m)^\[(이미지|지도|링크|구분선|표)\].*$', '', body)
plain = re.sub(r'(?m)^#.*$', '', plain).replace('[인용구] ', '')
plain = re.sub(r'\n{3,}', '\n\n', plain).strip()
d = dict(글자수=len(plain), 표=tag('표'), 내부링크=tag('링크'), 지도=tag('지도'), 사진=tag('이미지'),
         숫자표현=len(re.findall(NUM, plain)), 홍보문구=sum(plain.count(w) for w in PROMO))
rules = [('글자수', d['글자수'] >= 2300, '2,300자 이상 (사실이 부족하면 늘리지 말고 자료 요청)'),
         ('표', d['표'] >= 1, '네이버 표 1개 이상'), ('내부링크', d['내부링크'] >= 1, '관련 글 1~2개'),
         ('지도', d['지도'] <= 1, '확인된 단지 1곳만'), ('숫자표현', d['숫자표현'] >= 4, '확인된 숫자 4개 이상'),
         ('홍보문구', d['홍보문구'] <= 1, '합쳐서 1회까지')]
print('[초안]', ' / '.join(f'{k} {v}' for k, v in d.items()))
for k, ok, why in rules:
    print('  ', 'OK  ' if ok else '확인', k, d[k], '-', why)
if len(sys.argv) > 2:
    blog = sys.argv[3] if len(sys.argv) > 3 else 'ieum_blog1'
    req = urllib.request.Request(f'https://m.blog.naver.com/PostView.naver?blogId={blog}&logNo={sys.argv[2]}',
        headers={'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148'})
    h = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
    i = h.find('se-main-container')
    if i < 0:
        sys.exit('발행 글 본문을 읽지 못했습니다. 글번호와 공개 여부를 확인하세요.')
    c = h[i:]
    p = dict(표=c.count('<table'), 지도=len(re.findall(r'se-map-title">', c)),
             내부링크=len(set(re.findall(r'blog\.naver\.com/ieum\w*/\d{9,}', c)) - {f'blog.naver.com/{blog}/{sys.argv[2]}'}))
    print('[발행본]', ' / '.join(f'{k} {v}' for k, v in p.items()))
    for k in p:
        if p[k] != d[k]:
            print('   확인', k, f'초안 {d[k]} → 발행본 {p[k]}')
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', c)))
    lost = [l.strip() for l in plain.split('\n') if len(l.strip()) > 15 and '|' not in l
            and re.sub(r'\s', '', l) not in re.sub(r'\s', '', txt)]
    print('   초안과 달라진 문장', len(lost), '개 (오타·누락 확인)')
    for l in lost[:15]:
        print('     -', l)
