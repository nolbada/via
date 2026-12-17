import sys,re,json,difflib,importlib.util
path,G=sys.argv[1],sys.argv[2]
spec=importlib.util.spec_from_file_location('m',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
src={o['no']:o for o in json.load(open('an/src_g%s.json'%G,encoding='utf8'))}
fin=json.load(open('final_g%s.json'%G,encoding='utf8'))
emo=re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]')
hang=re.compile('[가-힣]')
def norm(s): return re.sub(r'[^A-Za-z0-9]','',s).lower()
err=[];warn=[]
nos=[it['no'] for it in m.ITEMS]
if len(nos)!=len(set(nos)):err.append('duplicate no')
for it in m.ITEMS:
    n=it['no'];s=src.get(n)
    if not s: err.append(f'{n}: no such item');continue
    cs=s['choice_sentences']
    if len(it['sents'])!=len(cs):err.append(f'{n}: sents {len(it["sents"])} != {len(cs)}');continue
    for sd,c in zip(it['sents'],cs):
        lb=sd['lb'];ids=f'{n}{lb}'
        if lb!=''.join(c['labs']):err.append(f'{ids}: label should be {"".join(c["labs"])}')
        ch=sd['ch']
        if not 2<=len(ch)<=8:warn.append(f'{ids}: {len(ch)} chunks')
        en=''.join(x[0] for x in ch);en=re.sub(r'</?t>','',en)
        srcs=c['text']
        # abc: remove "(A) x / y" option pairs -> tolerate: compare with ratio
        a=norm(en);b=norm(re.sub(r'\([A-C]\)','',srcs))
        r=difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
        sub=a in b
        if not sub and r<0.8:err.append(f'{ids}: english mismatch ratio {r:.2f}\n   chunks: {en}\n   source: {srcs}')
        elif not sub and r<0.93:warn.append(f'{ids}: ratio {r:.2f} {en}')
        for x in ch:
            if len(x)!=4:err.append(f'{ids}: chunk tuple len {len(x)}');continue
            if not x[1].strip() or not hang.search(x[1]):err.append(f'{ids}: empty korean for {x[0]}')
            if x[2] not in ('S','V','M',''):err.append(f'{ids}: role {x[2]}')
            if not x[0].strip():err.append(f'{ids}: empty english')
        if not any('<t>' in x[0] for x in ch):warn.append(f'{ids}: no <t> highlight')
        if not any(x[2]=='V' for x in ch):warn.append(f'{ids}: no V chunk')
        if not 2<=len(sd['chips'])<=5:warn.append(f'{ids}: chips {len(sd["chips"])}')
        for k,t in sd['chips']:
            if k not in 'svmc' or len(k)!=1:err.append(f'{ids}: chip kind {k}')
        if not sd['tr'].strip() or not hang.search(sd['tr']):err.append(f'{ids}: tr')
        if not sd['tr'].rstrip().endswith(('.','?','!','"',"'",'”','’','다','요')):warn.append(f'{ids}: tr ending')
        nt=sd['note'];bx=sd['box']
        if not (isinstance(nt,tuple) and len(nt)==2 and nt[0] and nt[1]):err.append(f'{ids}: note');continue
        if not (isinstance(bx,tuple) and len(bx)==2 and bx[1].count('\n')>=1):err.append(f'{ids}: box needs 2+ lines');continue
        txt=' '.join([sd['tr'],nt[0],nt[1],bx[0],bx[1]]+[x[1]+x[3] for x in ch]+[t for k,t in sd['chips']])
        if emo.search(txt):err.append(f'{ids}: emoji')
        if len(nt[1])<40:warn.append(f'{ids}: note short')
        if '→' in nt[1] or '->' in nt[1]:warn.append(f'{ids}: arrow in note')
        # english words in note without hangul nearby
        for w in re.finditer(r'(?<![A-Za-z가-힣])([A-Za-z][A-Za-z\' -]{1,40}[A-Za-z])(?![A-Za-z])',nt[1]):
            pass
print(f'{path}: items {len(m.ITEMS)} nos {min(nos)}-{max(nos)}  ERR {len(err)}  WARN {len(warn)}')
for e in err:print('ERR',e)
for w in warn[:40]:print('WARN',w)
sys.exit(1 if err else 0)
