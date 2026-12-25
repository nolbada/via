# 사용: python3 -I an/wm_check.py an/wm_out/파일.json [...]   (파일마다 검사, 오류 출력)
import sys,json,re
T={(t['G'],t['no']):t for t in json.load(open('/home/claude/w/b/an/wm_in/all.json'))}
def plain(e):
    e=re.sub(r'\(\((.+?)\)\)','',e); e=re.sub(r'</?t>','',e)
    return re.sub(r'[_|【】\s\[\]]','',e)
def src(s): return re.sub(r'[_|【】\s\[\]]','',s)
NOV={('1-37','④'),('1-79','④'),('1-81','②'),('2-20','①'),('2-29','③'),('2-38','⑤'),('2-75','④')}
def check(path):
    err=[];D=json.load(open(path,encoding='utf8'))
    for key,v in D.items():
        G,no=map(int,key.split('-'));t=T[(G,no)];want={e['lb']:e for e in t['entries']}
        if set(v)!=set(want): err.append(f'{key}: 라벨 불일치 {sorted(v)} != {sorted(want)}')
        for lb,d in v.items():
            if lb not in want: continue
            w=want[lb];k=f'{key} {lb}'
            try:
                x,why=d['fix'];ch=d['ch'];st,lines=d['study']
                if not re.search(r'\((X|O)\)',x) or '(O)' not in x: err.append(f'{k}: fix 형식 {x}')
                wrongform = w.get('is_answer') and True
                if w['is_answer'] and '(X)' not in x: err.append(f'{k}: 정답 문항 fix에 (X) 필요')
                if not w['is_answer'] and '(X)' in x: err.append(f'{k}: 오답 보기 fix에는 (X) 금지')
                got=plain(''.join(c[2] for c in ch)).rstrip('.?!”"');exp=src(w['sentence']).rstrip('.?!”"')
                if got!=exp: err.append(f'{k}: 영어가 원문과 다름\n   got={got}\n   exp={exp}')
                for c in ch:
                    col,memo,en,ko=c
                    if col not in('g','r','') or bool(col)!=bool(memo): err.append(f'{k}: 메모색/메모 {col!r} {memo!r}')
                    if not ko.strip() or not re.search('[가-힣]',ko): err.append(f'{k}: 한글 없음 {en}')
                    if en.count('|')%2 or len(re.findall(r'_',en))%2 or en.count('<t>')!=en.count('</t>') or en.count('((')!=en.count('))'): err.append(f'{k}: 표시 짝 안 맞음 {en}')
                    if re.search(r'_[^_]*(<t>|</t>)[^_]*$',en) and en.count('_')%2: pass
                j=''.join(c[2] for c in ch)
                if j.count('【')!=j.count('】'): err.append(f'{k}: 【 】 짝')
                if '<t>' not in j: err.append(f'{k}: 출제 자리 <t> 없음')
                if '_' not in j and (key,lb) not in NOV: err.append(f'{k}: 동사 _밑줄_ 없음')
                if not any(c[0]=='r' for c in ch): err.append(f'{k}: 빨간 메모(출제 포인트) 없음')
                if not (2<=len(ch)<=14): err.append(f'{k}: 조각 수 {len(ch)}')
                if not (st and 1<=len(lines)<=3): err.append(f'{k}: study 형식')
                if w['is_answer']:
                    m=d.get('must')
                    if not m or not m[0] or not (2<=len(m[1])<=4): err.append(f'{k}: must 필요')
                elif d.get('must'): err.append(f'{k}: must는 정답에만')
            except Exception as ex: err.append(f'{k}: 구조 오류 {ex!r}')
    return len(D),err
if __name__=='__main__':
    for p in sys.argv[1:]:
        n,e=check(p);print(p,'문항',n,'오류',len(e));print('\n'.join(e[:60]))
