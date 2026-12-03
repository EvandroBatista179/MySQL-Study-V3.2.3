"""Consultas e validações para manutenção excepcional; não conecta ao servidor."""
import re
from geradores import q, alvo

DEPENDENCIAS = '''SELECT k.TABLE_SCHEMA, k.TABLE_NAME, k.COLUMN_NAME,
       k.CONSTRAINT_NAME, k.REFERENCED_TABLE_SCHEMA,
       k.REFERENCED_TABLE_NAME, k.REFERENCED_COLUMN_NAME,
       k.ORDINAL_POSITION, k.POSITION_IN_UNIQUE_CONSTRAINT,
       r.DELETE_RULE, r.UPDATE_RULE, r.MATCH_OPTION
FROM information_schema.KEY_COLUMN_USAGE k
JOIN information_schema.REFERENTIAL_CONSTRAINTS r
 ON r.CONSTRAINT_SCHEMA = k.CONSTRAINT_SCHEMA
 AND r.CONSTRAINT_NAME = k.CONSTRAINT_NAME
 AND r.TABLE_NAME = k.TABLE_NAME
WHERE k.REFERENCED_TABLE_SCHEMA = %s AND k.REFERENCED_TABLE_NAME = %s
ORDER BY k.TABLE_SCHEMA, k.TABLE_NAME, k.CONSTRAINT_NAME, k.ORDINAL_POSITION'''
PK = '''SELECT k.COLUMN_NAME, c.COLUMN_TYPE, c.EXTRA, k.ORDINAL_POSITION
FROM information_schema.TABLE_CONSTRAINTS t
JOIN information_schema.KEY_COLUMN_USAGE k ON k.CONSTRAINT_SCHEMA=t.CONSTRAINT_SCHEMA
 AND k.TABLE_SCHEMA=t.TABLE_SCHEMA AND k.TABLE_NAME=t.TABLE_NAME AND k.CONSTRAINT_NAME=t.CONSTRAINT_NAME
JOIN information_schema.COLUMNS c ON c.TABLE_SCHEMA=k.TABLE_SCHEMA AND c.TABLE_NAME=k.TABLE_NAME AND c.COLUMN_NAME=k.COLUMN_NAME
WHERE t.CONSTRAINT_TYPE='PRIMARY KEY' AND t.TABLE_SCHEMA=%s AND t.TABLE_NAME=%s
ORDER BY k.ORDINAL_POSITION'''

def ids(old,new,typ='bigint unsigned'):
    m=re.fullmatch(r'(tinyint|smallint|mediumint|int|integer|bigint)(?:\(\d+\))?( unsigned)?',typ.lower())
    if not m: raise ValueError('Somente PK inteira simples é suportada.')
    bits={'tinyint':8,'smallint':16,'mediumint':24,'int':32,'integer':32,'bigint':64}[m[1]]
    maximum=2**(bits if m[2] else bits-1)-1
    if not all(re.fullmatch(r'[0-9]{1,20}',str(x)) for x in (old,new)): raise ValueError('Informe IDs inteiros positivos.')
    a,b=int(old),int(new)
    if not (0<a<=maximum and 0<b<=maximum) or a==b: raise ValueError('IDs iguais ou fora do intervalo permitido.')
    return a,b

def pk_importada(model,banco,tabela):
    if not model or model['banco']!=banco: return None
    t=model['tabelas'].get(tabela,{})
    if not t.get('ddl'): return None
    keys=[]
    for r in t['restricoes']:
        m=re.match(r'PRIMARY\s+KEY\s*\(([^)]+)\)',r,re.I)
        if m: keys.extend(v.strip().strip('`') for v in m[1].split(','))
    for n,d in t['campos'].items():
        if re.search(r'\bPRIMARY\s+KEY\b',d['definicao'],re.I): keys.append(n)
    return list(dict.fromkeys(keys))

def proteger_update(model,banco,tabela,pairs):
    pk=pk_importada(model,banco,tabela)
    if not pk: raise ValueError('Importe DDL com chave primária identificada antes de gerar UPDATE convencional.')
    t=model['tabelas'][tabela]
    if any(c.strip('`') not in t['campos'] for c,v in pairs): raise ValueError('Campo não existe na estrutura importada.')
    if any(c.strip('`').casefold() in [x.casefold() for x in pk] for c,v in pairs):
        raise ValueError('Alteração de PK: use a aba Manutenção de IDs. Não execute UPDATE simples sem analisar dependências.')

def preflight(b,t,c,old,new):
    a,bnew=ids(old,new); target=alvo(b,t); col=q(c)
    return f'''-- Execute apenas as consultas; não modifica registros.
SELECT CURRENT_USER(), @@SESSION.foreign_key_checks;
SELECT TABLE_SCHEMA, TABLE_NAME, ENGINE, TABLE_TYPE
FROM information_schema.TABLES WHERE TABLE_SCHEMA='{b}' AND TABLE_NAME='{t}';
{PK.replace('%s',"'"+b+"'",1).replace('%s',"'"+t+"'",1)};
{DEPENDENCIAS.replace('%s',"'"+b+"'",1).replace('%s',"'"+t+"'",1)};
SELECT * FROM {target} WHERE {col} IN ({a}, {bnew});
SHOW CREATE TABLE {target};
-- Confira PK, tipo, existência e dependências antes de continuar.
-- Metadados importados não comprovam o estado real do banco.'''

def troca_fk(r,temp,restaurar=False):
    if r['MATCH_OPTION']!='NONE' or r['DELETE_RULE'] not in ('RESTRICT','NO ACTION','CASCADE','SET NULL') or r['UPDATE_RULE'] not in ('RESTRICT','NO ACTION'): raise ValueError('Regra referencial não suportada.')
    original=r['CONSTRAINT_NAME']; drop,add=(temp,original) if restaurar else (original,temp)
    return (f"ALTER TABLE {alvo(r['TABLE_SCHEMA'],r['TABLE_NAME'])} DROP FOREIGN KEY {q(drop)},\n"
            f"ADD CONSTRAINT {q(add)} FOREIGN KEY ({q(r['COLUMN_NAME'])}) REFERENCES "
            f"{alvo(r['REFERENCED_TABLE_SCHEMA'],r['REFERENCED_TABLE_NAME'])} ({q(r['REFERENCED_COLUMN_NAME'])})\n"
            f"ON DELETE {r['DELETE_RULE']} ON UPDATE {r['UPDATE_RULE'] if restaurar else 'CASCADE'};")
