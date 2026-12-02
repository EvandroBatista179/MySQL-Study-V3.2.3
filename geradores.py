import re
from copy import deepcopy
from importador import ID

def q(s):
    if not re.fullmatch(ID,s): raise ValueError('Identificador inválido: '+s)
    return '`'+s+'`'
def alvo(b,t): return q(b)+'.'+q(t)
def literal(s,t='Texto'):
    if t=='NULL': return 'NULL'
    if t=='Número':
        if not re.fullmatch(r'-?\d+(?:\.\d+)?',s): raise ValueError('Informe número decimal com ponto.')
        return s
    # Hexadecimal UTF-8 evita ambiguidades de escape e SQL_MODE.
    return "CONVERT(X'"+s.encode('utf8').hex()+"' USING utf8mb4)" if any(c in s for c in "\\\x00\n\r") else "'"+s.replace("'","''")+"'"
def tipo(s):
    s=s.upper().strip()
    if not re.fullmatch(r'(?:INT|BIGINT|SMALLINT|TINYINT|DATE|DATETIME|TIMESTAMP|TEXT|BOOLEAN|FLOAT|DOUBLE|JSON|(?:VAR)?CHAR\([1-9]\d{0,4}\)|DECIMAL\([1-9]\d?,\s*\d{1,2}\))',s): raise ValueError('Tipo não suportado. Ex.: INT, VARCHAR(100), DECIMAL(10,2).')
    if s.startswith('DECIMAL'):
        p,d=map(int,re.findall(r'\d+',s));
        if p>65 or d>30 or d>p: raise ValueError('Precisão DECIMAL inválida.')
    return s
def coluna(n,t,nn=False,pk=False,ai=False,unique=False):
    t=tipo(t)
    if ai and (not pk or t not in ('INT','BIGINT','SMALLINT','TINYINT')): raise ValueError('AUTO_INCREMENT exige chave primária inteira neste gerador.')
    return q(n)+' '+t+(' NOT NULL' if nn or pk else '')+(' AUTO_INCREMENT' if ai else '')+(' PRIMARY KEY' if pk else '')+(' UNIQUE' if unique else '')
def merge(a,b):
    if not a: return deepcopy(b)
    if a['banco']!=b['banco']: raise ValueError('Selecione arquivos do mesmo banco.')
    m=deepcopy(a)
    for n,t in b['tabelas'].items():
        old=m['tabelas'].setdefault(n,{'campos':{},'ddl':'','restricoes':[]})
        if t['ddl']: m['tabelas'][n]=deepcopy(t)
        else:
            for c,d in t['campos'].items(): old['campos'].setdefault(c,d)
    for k in ('relacoes','ligacoes'):
        for r in b[k]:
            if r not in m[k]: m[k].append(deepcopy(r))
    m['formato']='combinado'; return m
