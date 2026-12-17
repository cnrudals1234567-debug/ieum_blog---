"""작성용 원고에서 광고주용 원고를 만든다.
사용: python make_advertiser.py "<[작성용]_X_본문.txt 경로>"
→ 같은 폴더에 [광고주용]_X_원고.txt 생성, 본문 글자 수 출력
"""
import re, sys, os
src = sys.argv[1]
t = open(src, encoding='utf-8').read()
title = re.search(r'\[제목\] (.*)', t).group(1).strip()
cat = re.search(r'\[카테고리\] (.*)', t).group(1).strip()
body = t.split('──────────────────────────────────────')[1]
out = [re.sub(r'^\[인용구\] ', '■ ', l) for l in body.split('\n')
       if not re.match(r'\[(이미지|지도|링크|구분선|표)\]', l)]
b = re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()
dst = os.path.join(os.path.dirname(src),
                   os.path.basename(src).replace('[작성용]', '[광고주용]').replace('_본문.txt', '_원고.txt'))
open(dst, 'w', encoding='utf-8').write(f'제목: {title}\n카테고리: {cat}\n\n{b}\n')
main = b.split('\n#')[0]
print(os.path.basename(dst), '| 본문 공백포함', len(main.strip()), '/ 공백제외', len(re.sub(r'\s', '', main)))
