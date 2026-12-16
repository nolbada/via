import json,sys,re
vol=sys.argv[2] if len(sys.argv)>2 else 's1'
u=int(sys.argv[1]); ind=json.load(open(f'in/{vol}_u{u:02d}.json',encoding='utf8'))
try: out=json.load(open(f'out/{vol}_u{u:02d}.json',encoding='utf8'))
except Exception as ex: print('ERR 출력 파일 없음/JSON 오류',ex); sys.exit(1)
err=[]
emo=re.compile('[\U0001F000-\U0001FFFF☀-➿←-⇿]')
if len(out)!=len(ind['items']): err.append(f'개수 {len(out)} != {len(ind["items"])}')
easy=0
for a,b in zip(ind['items'],out):
    n=a['n']
    if b.get('n')!=n: err.append(f'{n}: n 불일치 {b.get("n")}');continue
    ch=b.get('chunks') or []
    if not (2<=len(ch)<=9): err.append(f'{n}: 덩어리 수 {len(ch)}')
    j=''.join(c[0] for c in ch).replace(' ','')
    if j!=a['sentence'].replace(' ',''): err.append(f'{n}: 영어 이어붙임 불일치\n   {j}\n   {a["sentence"].replace(" ","")}')
    hs=0;vok=False
    for c in ch:
        if len(c)!=5: err.append(f'{n}: 덩어리 형식 {c}');continue
        en,ko,k,lab,h=c
        if k not in ('S','V','O','C','M',''): err.append(f'{n}: 성분 {k}')
        if not en.strip() or not ko.strip(): err.append(f'{n}: 빈 덩어리')
        if k and not lab.strip(): err.append(f'{n}: 이름표 없음 {en}')
        if k=='V':
            vok=True
            if not re.search(r'원형 [A-Za-z\- ]+ \S',lab): err.append(f'{n}: V 원형·뜻 형식 {lab}')
        if h: hs+=1
        if '→' in lab or '→' in ko: err.append(f'{n}: 화살표')
        if emo.search(en+ko+lab): err.append(f'{n}: 이모지')
        if re.search(r'[A-Za-z]',ko) and False: pass
    if not vok: err.append(f'{n}: V 덩어리 없음')
    if not (1<=hs<=3): err.append(f'{n}: 강조 수 {hs}')
    ans=a['opts'][a['ans']]
    if not any(h and ans.split()[0].lower().strip('.,') in c[0].lower() for c in ch for h in [c[4]]):
        err.append(f'{n}: 정답 단어가 강조 덩어리에 없음 ({ans})')
    wr=a['opts'][1-a['ans']]
    w=b.get('wrong','');y=b.get('why','')
    if not w.startswith(wr) or '고르기 쉬운 이유:' not in w: err.append(f'{n}: wrong 형식 {w[:40]}')
    if len(y)<25: err.append(f'{n}: why 너무 짧음')
    if emo.search(w+y+b.get('easy','')): err.append(f'{n}: 이모지(해설)')
    e=b.get('easy','')
    if e:
        easy+=1
        if len(e)<30: err.append(f'{n}: easy 너무 짧음')
        if re.search(r'[A-Za-z]{4,}',e): err.append(f'{n}: easy에 영어 단어')
print(f'단원 {u}: 문항 {len(out)}, easy {easy}개, 오류 {len(err)}')
for e in err[:60]: print(' ',e)
sys.exit(1 if err else 0)
