# 어법제대로식 단어 표시.  조각=(메모색 g|r|'', 메모, 영어, 한글)
# 영어 표시: _동사_ 굵은 밑줄 · |접속사/관계사| 상자 · <t>출제 자리</t> 노랑 · 【 】 절 묶음 · ((생략된 말)) 빨강
import html,re
E=html.escape
def en(s):
    s=E(s).replace('&lt;t&gt;','<mark class="wt">').replace('&lt;/t&gt;','</mark>')
    s=re.sub(r'_([^_]+)_',r'<b class="wv">\1</b>',s);s=re.sub(r'\|([^|]+)\|',r'<span class="wc">\1</span>',s)
    s=re.sub(r'\(\((.+?)\)\)',r'<span class="wo">(\1)</span>',s)
    return s.replace('【','<b class="wb">【</b>').replace('】','<b class="wb">】</b>')
def fx(x): return ' '.join(f'<b class="{"wx" if p.endswith("(X)") else "wok"}">{E(p.strip())}</b>' for p in re.findall(r'.+?\((?:X|O)\)',x))
def row(d):
    ch=''.join(f'<span class="wk"><i class="wm {c}">{E(m)}</i><span class="we">{en(e)}</span><i class="wko">{E(k)}</i></span>'+('' if i==len(d['ch'])-1 else '<span class="ws">/</span>') for i,(c,m,e,k) in enumerate(d['ch']))
    return f'<div class="wr">{ch}</div>'
def block(d):
    x,why=d['fix']
    ch=''.join(f'<span class="wk"><i class="wm {c}">{E(m)}</i><span class="we">{en(e)}</span><i class="wko">{E(k)}</i></span>'+('' if i==len(d['ch'])-1 else '<span class="ws">/</span>') for i,(c,m,e,k) in enumerate(d['ch']))
    st=''.join(f'<div>{E(l)}</div>' for l in d['study'][1])
    note=''
    if d.get('must'): note='<div class="wn"><span>꼭 정리해야 할 사항</span><h5>'+E(d['must'][0])+'</h5>'+''.join(f'<div>{E(l)}</div>' for l in d['must'][1])+'</div>'
    return f'<div class="wa"><div class="wh">문장 구조 분석</div><div class="wf"><span>어법분석</span>{fx(x)} {E(why)}</div><div class="wl">굵은 밑줄 동사 · 노란 형광 출제 자리 · 상자 접속사/관계사 · 【 】 절 묶음 · 빨간 (괄호) 생략된 말</div><div class="wr">{ch}</div><div class="wst"><span>Study</span><b>{E(d["study"][0])}</b>{st}</div>{note}</div>'
def load(G):
    import glob,json,os
    d={}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wm_out','*.json'))):
        for k,v in json.load(open(f,encoding='utf8')).items():
            g,n=k.split('-')
            if g==str(G): d[int(n)]=v
    return d
CSS='''.wa{margin-top:12px;border:1px solid #bfe0cb;border-radius:12px;background:#fff;padding:12px 14px;color:#222}.wa i{font-style:normal}.wh{font-size:14px;font-weight:800;color:#1b7a4b}.wf{margin:6px 0;font-size:16px;line-height:1.6}.wf span{background:#2f6fd0;color:#fff;font-size:12.5px;font-weight:700;border-radius:4px;padding:2px 8px;margin-right:6px}.wf .wx{color:#c92a2a}.wf .wok{color:#1b7a4b}.wl{font-size:12px;color:#777;margin-bottom:8px}.wr{display:flex;flex-wrap:wrap;align-items:flex-end;gap:10px 4px}.wk{display:inline-flex;flex-direction:column;max-width:100%}.wm{font-size:12.5px;font-weight:700;line-height:1.35;color:#1b7a4b}.wm.g{border-top:1.5px solid #1b7a4b}.wm.r{color:#c92a2a;border-top:1.5px solid #c92a2a}.we{font-size:19px;line-height:1.55}.wko{font-size:13.5px;color:#555;line-height:1.4}.ws{color:#999;font-size:18px;align-self:center;padding:0 3px}.wv{font-weight:800;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}.wc{border:1.6px solid #222;border-radius:4px;padding:0 4px;font-weight:700}.wa mark.wt{background:#ffe773;border-radius:3px;padding:0 2px;color:inherit}.wo{color:#d6332f;font-size:.88em}.wb{color:#1b7a4b}.wst{margin-top:12px;border:1.5px solid #1b7a4b;border-radius:9px;padding:8px 12px;font-size:15px;line-height:1.7}.wst span{background:#2f6fd0;color:#fff;font-size:12px;font-weight:700;border-radius:4px;padding:2px 8px;margin-right:6px}.wst b{color:#1b5e3a}.wn{margin-top:12px;border:1.5px solid #1f2d5c;border-radius:10px;padding:10px 14px;font-size:15.5px;line-height:1.75}.wn span{background:#1f2d5c;color:#fff;font-size:13px;font-weight:700;border-radius:5px;padding:3px 10px}.wn h5{margin:8px 0 2px;font-size:18px;color:#1f2d5c}'''
