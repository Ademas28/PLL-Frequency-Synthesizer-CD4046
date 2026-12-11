import sys,re
def tok(s):
    i=0;n=len(s)
    while i<n:
        c=s[i]
        if c in '()': yield c; i+=1
        elif c.isspace(): i+=1
        elif c=='"':
            j=i+1;b=[]
            while s[j]!='"':
                if s[j]=='\\': b.append(s[j:j+2]); j+=2
                else: b.append(s[j]); j+=1
            yield ('S',''.join(b)); i=j+1
        else:
            j=i
            while j<n and not s[j].isspace() and s[j] not in '()': j+=1
            yield s[i:j]; i=j
def parse(s):
    st=[[]]
    for t in tok(s):
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0]
def dump(x,ind=0):
    if isinstance(x,list):
        return '('+' '.join(dump(e) for e in x)+')'
    if isinstance(x,tuple): return '"'+x[1]+'"'
    return x
def find_sym(lib,name):
    s=open(lib,encoding='utf-8').read()
    t=parse(s)[0]
    for e in t:
        if isinstance(e,list) and e and e[0]=='symbol' and e[1][1]==name: return e
