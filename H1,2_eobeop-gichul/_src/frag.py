import sys,html;sys.path.insert(0,"/home/claude/w/b/an")
import glob,importlib.util
_C={}
def _items(G):
    if G in _C:return _C[G]
    d={}
    files=sorted(glob.glob('/home/claude/w/b/an/parts/g%s_*.py'%G))
    if G=='2':files=['/home/claude/w/b/an/data.py']+files
    for f in files:
        sp=importlib.util.spec_from_file_location('m',f);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
        for it in m.ITEMS:d[it['no']]=it
    _C[G]=d;return d
E=html.escape
def mk(t):
    t=E(t,quote=False);return t.replace('&lt;t&gt;','<mark>').replace('&lt;/t&gt;','</mark>')
import re as _re
def _tag(t):
    return _re.sub(r'\s*→\s*(.+)$',r' (바른 형태 \1)',t)
def ck(c):
    en,ko,role,tag=c;tag=_tag(tag);en=en.lstrip('/ ').strip();r=role if role in('S','V','M') else ''
    return f'<span class="a_ck a_r{r}"><em>{E(tag)}</em><b>{mk(en)}</b><i>{E(ko)}</i></span>'
def frag(no,G):
    it=_items(G).get(no)
    if not it: return ''
    out=''
    for j,s in enumerate(it['sents']):
        chunks='<span class="a_sl">/</span>'.join(ck(c) for c in s['ch'])
        chips=''.join(f'<span class="a_cp a_{k}">{E(t)}</span>' for k,t in s['chips'])
        n=s['note'];b=s['box'];lines=''.join(f'<div>{mk(l)}</div>' for l in b[1].split('\n'))
        out+=f'''<a class="a_sb" data-an="{j}">{E(s["lb"])} 문장 분석</a><div class="a_sd" hidden><div class="a_cks">{chunks}</div><div class="a_chips">{chips}</div><div class="a_tr"><span class="a_k">해석</span>{E(s["tr"])}</div><div class="a_nt"><b>함께 알아둘 것 — {E(n[0])}</b><br>{E(n[1])}</div><div class="a_bx"><div class="a_bh"><span>꼭 정리해야 할 사항</span><small>{E(b[0].replace(' → ',' = '))}</small></div>{lines}</div></div>'''
    return f'<div class="a_wrap" hidden>{out}</div>'
def ablock(no,G,lb,wrong=None,right=None,why=None):
    it=_items(G).get(no)
    if not it: return ''
    ss=[x for x in it['sents'] if x['lb']==lb]
    if not ss: return ''
    s=ss[0]
    chunks='<span class="a_sl">/</span>'.join(ck(c) for c in s['ch'])
    chips=''.join(f'<span class="a_cp a_{k}">{E(t)}</span>' for k,t in s['chips'])
    b=s['box'];lines=''.join(f'<div>{mk(l)}</div>' for l in b[1].split('\n'))
    fx=''
    if right:
        fx=f'<div class="ba_x"><b class="x">{E(wrong)}</b><span class="ar">&rarr;</span><b class="o">{E(right)}</b><span class="why">{E(why or "")}</span></div>'
    return f'<div class="ba"><div class="ba_h">문장 구조 분석</div>{fx}<div class="a_cks">{chunks}</div><div class="a_chips">{chips}</div><div class="a_bx"><div class="a_bh"><span>{E(b[0])}</span></div>{lines}</div></div>'

CSS='''
.a_wrap{margin:10px 0}.a_sb{display:block;text-align:center;margin:8px 0 0;padding:12px 6px;border-radius:12px;font-weight:800;font-size:15px;background:#eef2ff;color:#1f2d5c;cursor:pointer}.a_sb.on{background:#1f2d5c;color:#fff}
.a_sd{background:#fff;border:1px solid #d9deee;border-radius:12px;padding:10px 12px;margin-top:6px}
.a_cks{display:flex;flex-wrap:wrap;align-items:flex-end;gap:4px 0;line-height:1.3}.a_sl{color:#8b93b0;margin:0 4px;align-self:center;font-size:17px}
.a_ck{display:inline-flex;flex-direction:column;padding:1px 5px;border-radius:6px}.a_ck em{font-style:normal;font-size:10px;color:#4a5578;min-height:12px}
.a_ck b{font-size:17px;font-weight:600}.a_ck i{font-style:normal;font-size:12px;color:#5b647f;margin-top:1px}
.a_rS{background:#dbe7ff}.a_rS b{color:#0f3a9a}.a_rV{background:#d7f3df}.a_rV b{color:#0b6b2c}.a_rM{background:#eceef3}.a_rM b{color:#3d4560}
.a_sd mark{background:#ffe066;padding:0 2px;border-radius:3px}
.a_chips{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}.a_cp{font-size:12.5px;border-radius:6px;padding:2px 8px}.a_s{background:#dbe7ff;color:#0f3a9a}.a_v{background:#d7f3df;color:#0b6b2c}.a_m{background:#eceef3;color:#3d4560}.a_c{background:#ffe9c8;color:#8a4b00}
.a_tr{font-size:14px;line-height:1.6;background:#f6f8fd;border-radius:8px;padding:7px 10px;margin:6px 0}.a_k{background:#1b7a4b;color:#fff;border-radius:5px;padding:0 6px;font-size:12px;font-weight:700;margin-right:7px}
.a_nt{font-size:13.5px;line-height:1.6;background:#fff6dd;border-left:4px solid #f0a020;border-radius:6px;padding:7px 10px;margin:6px 0}
.a_bx{border:2px solid #2b3a6b;border-radius:8px;padding:0 0 6px;margin-top:8px;font-size:14px;line-height:1.7}.a_bx>div:not(.a_bh){padding:0 10px}
.a_bh{display:flex;justify-content:space-between;align-items:center;background:#2b3a6b;color:#fff;padding:3px 10px;border-radius:5px 5px 0 0;margin-bottom:4px}.a_bh span{font-weight:700;font-size:13px}.a_bh small{font-size:12px;opacity:.85}
.ba{margin-top:8px;background:#fff;border:1px solid #cfe6d0;border-radius:10px;padding:8px 10px;color:#222}.ba_h{font-size:12px;font-weight:800;color:#1b7a4b;margin-bottom:5px}
.ba_x{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:15px;margin-bottom:8px}.ba_x .x{color:#d64545;text-decoration:line-through}.ba_x .o{color:#1b7a4b}.ba_x .ar{color:#888}.ba_x .why{font-size:12.5px;background:#fff6dd;border-radius:6px;padding:1px 8px;color:#7a5200}
.ba,.ba .ba_h,.ba .ba_x .why,.ba .a_cp,.ba .a_nt,.ba .a_bx,.ba .a_ck em,.ba .a_ck i{font-family:"Malgun Gothic","Apple SD Gothic Neo","Noto Sans CJK KR",sans-serif}.ba mark{background:#ffe066;padding:0 2px;border-radius:3px}
@media(max-width:520px){.a_ck b{font-size:15.5px}.a_sd{padding:8px}}
'''
