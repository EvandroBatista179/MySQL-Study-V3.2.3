"""Importação local de metadados; nunca executa SQL."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ID = r'[A-Za-z_][A-Za-z0-9_]{0,63}'
TOKEN = rf'`?({ID})`?'

def split_top(s):
    parts=[]; start=0; depth=0; quote=None; i=0
    while i<len(s):
        c=s[i]
        if quote:
            if c=='\\' and quote!='`': i+=2; continue
            if c==quote:
                if i+1<len(s) and s[i+1]==quote: i+=2; continue
                quote=None
        elif c in "'\"`": quote=c
        elif c=='(': depth+=1
        elif c==')': depth-=1
        elif c==',' and depth==0: parts.append(s[start:i].strip()); start=i+1
        i+=1
    return parts+[s[start:].strip()]

def carregar(caminho, banco_padrao=''):
    p=Path(caminho); s=p.read_text(encoding='utf-8-sig'); ext=p.suffix.lower()
    m={'banco':banco_padrao,'tabelas':{},'relacoes':[], 'ligacoes':[], 'formato':ext}
    def tabela(n): return m['tabelas'].setdefault(n, {'campos':{},'ddl':'','restricoes':[]})
    if ext=='.sql':
        # Escopo: DDL MySQL convencional exportado pelo DBeaver/mysqldump.
        nomes=set(re.findall(r'(?im)^\s*(?:ALTER TABLE|CREATE TABLE(?: IF NOT EXISTS)?)\s+'+TOKEN+r'\s*\.',s))
        nomes.update(re.findall(r'(?im)^\s*USE\s+'+TOKEN+r'\s*;',s))
        if len(nomes)>1: raise ValueError('Importe um banco por arquivo SQL.')
        if nomes: m['banco']=next(iter(nomes))
        pat=r'(?ims)^\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:'+TOKEN+r'\s*\.\s*)?'+TOKEN+r'\s*\((.*?)\)\s*(?:ENGINE\b[^;]*|)\s*;'
        for a,n,body in re.findall(pat,s):
            t=tabela(n); t['ddl']='CREATE TABLE `'+n+'` (\n'+body.strip()+'\n);'
            for part in split_top(body):
                fk=re.search(r'\bFOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+(?:'+TOKEN+r'\s*\.\s*)?'+TOKEN+r'\s*\(([^)]+)\)',part,re.I)
                if fk:
                    cols,db,target,refs=fk.groups(); clean=lambda x:[v.strip().strip('`') for v in x.split(',')]
                    m['relacoes'].append({'origem':n,'destino':target,'banco_destino':db or m['banco'],'campos':clean(cols),'referencias':clean(refs)})
                if re.match(r'^(?:CONSTRAINT|PRIMARY\s+KEY|UNIQUE|KEY|INDEX|FOREIGN\s+KEY|CHECK|FULLTEXT|SPATIAL)\b',part,re.I): t['restricoes'].append(part); continue
                c=re.match(TOKEN+r'\s+([A-Za-z]+(?:\s*\([^)]*\))?(?:\s+unsigned)?)',part,re.I)
                if c: t['campos'][c[1]]={'tipo':c[2],'definicao':part}
        # ADD COLUMN apenas complementa tabelas sem definição CREATE; não duplica campos.
        for db,n,c,definition in re.findall(r'(?im)^\s*ALTER TABLE\s+'+TOKEN+r'\.'+TOKEN+r'\s+ADD\s+(?:COLUMN\s+)?'+TOKEN+r'\s+([^;]+);',s):
            t=tabela(n)
            if not t['ddl'] and c.upper() not in ('CONSTRAINT','PRIMARY','FOREIGN','UNIQUE','CHECK','KEY','INDEX'):
                t['campos'].setdefault(c,{'tipo':definition.split()[0],'definicao':definition})
    elif ext=='.graphml':
        root=ET.fromstring(s); ids={}
        for node in root.findall('.//{*}node'):
            labels=node.findall('.//{*}NodeLabel'); name=next((x.text.strip() for x in labels if x.get('configuration','').endswith('.name') and x.text),None)
            if not name: continue
            ids[node.get('id')]=name; t=tabela(name)
            for x in labels:
                if x.get('configuration','').endswith('.attributes'):
                    for c in (x.text or '').splitlines():
                        if c.strip(): t['campos'][c.strip()]={'tipo':'','definicao':''}
        for edge in root.findall('.//{*}edge'):
            a,b=ids.get(edge.get('source')),ids.get(edge.get('target'))
            if a and b: m['ligacoes'].append([a,b])
    elif ext=='.erd':
        root=ET.fromstring(s); ids={}; bancos=set()
        for e in root.findall('.//entity'):
            n=e.get('name'); fq=e.get('fq-name','')
            if not n: continue
            if '.' in fq: bancos.add(fq.rsplit('.',1)[0])
            ids[e.get('id')]=n; tabela(n)
        if len(bancos)>1: raise ValueError('Importe diagramas de um banco por vez.')
        if bancos: m['banco']=next(iter(bancos))
        for r in root.findall('.//relation'):
            a,b=ids.get(r.get('fk-ref')),ids.get(r.get('pk-ref'))
            if a and b: m['ligacoes'].append([a,b])
    else: raise ValueError('Formato não suportado.')
    if not m['tabelas']: raise ValueError('Nenhuma tabela reconhecida no arquivo.')
    return m

def join_sql(m, r):
    def q(n):
        if not re.fullmatch(ID,n): raise ValueError('Identificador não suportado: '+n)
        return '`'+n+'`'
    a=q(m['banco'])+'.'+q(r['origem']); b=q(r['banco_destino'] or m['banco'])+'.'+q(r['destino'])
    if not r['campos'] or len(r['campos'])!=len(r['referencias']): raise ValueError('Relacionamento incompleto.')
    cond=' AND '.join('a.'+q(x)+' = b.'+q(y) for x,y in zip(r['campos'],r['referencias']))
    return f'SELECT a.*, b.*\nFROM {a} AS a\nINNER JOIN {b} AS b ON {cond};'
