"""Operações parametrizadas, sem SQL arbitrário; metadados obtidos na conexão ativa."""
from geradores import q, alvo
from manutencao import PK, DEPENDENCIAS
from decimal import Decimal, InvalidOperation
from datetime import date, datetime, time
import json
SYSTEM={'mysql','sys','information_schema','performance_schema'}

def converter(raw, col, null=False):
    if null:
        if col['IS_NULLABLE']!='YES': raise ValueError('Campo não aceita NULL.')
        return None
    t=col['DATA_TYPE'].lower()
    if t in ('tinyint','smallint','mediumint','int','bigint','year'):
        return int(raw)
    if t in ('decimal','float','double'):
        try: v=Decimal(raw)
        except InvalidOperation: raise ValueError('Número inválido.')
        if not v.is_finite(): raise ValueError('Número deve ser finito.')
        return v
    if t=='date': return date.fromisoformat(raw)
    if t in ('datetime','timestamp'): return datetime.fromisoformat(raw)
    if t=='time': return time.fromisoformat(raw)
    if t=='json': json.loads(raw); return raw
    if t in ('char','varchar','text','tinytext','mediumtext','longtext','enum','set'): return raw
    raise ValueError('Tipo não suportado pelo editor: '+t)

class Banco:
    def __init__(self, conn): self.conn=conn
    def consulta(self, sql, params=()):
        with self.conn.cursor(dictionary=True,buffered=True) as c:
            c.execute(sql,params); return c.fetchall()
    def schemas(self): return [r['SCHEMA_NAME'] for r in self.consulta('SELECT SCHEMA_NAME FROM information_schema.SCHEMATA ORDER BY SCHEMA_NAME') if r['SCHEMA_NAME'].lower() not in SYSTEM]
    def tabelas(self,b): return self.consulta('SELECT TABLE_NAME, ENGINE, TABLE_TYPE FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s ORDER BY TABLE_NAME',(b,))
    def estrutura(self,b,t):
        if b.lower() in SYSTEM or b not in self.schemas(): raise ValueError('Schema não permitido.')
        q(b); q(t)
        info=[r for r in self.tabelas(b) if r['TABLE_NAME']==t]
        if not info: raise ValueError('Tabela inexistente.')
        cols=self.consulta('SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE, IS_NULLABLE, COLUMN_DEFAULT, EXTRA, GENERATION_EXPRESSION FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION',(b,t))
        pk=[r['COLUMN_NAME'] for r in self.consulta(PK,(b,t))]
        return info[0], {r['COLUMN_NAME']:r for r in cols}, pk
    def registros(self,b,t,limit=100):
        _,_,pk=self.estrutura(b,t)
        return self.consulta('SELECT * FROM '+alvo(b,t)+(' ORDER BY '+', '.join(map(q,pk)) if pk else '')+' LIMIT %s',(min(500,max(1,int(limit))),))
    def preparar(self,b,t,op,values,key):
        info,cols,pk=self.estrutura(b,t)
        if info['ENGINE']!='InnoDB' or info['TABLE_TYPE']!='BASE TABLE': raise ValueError('Edição exige tabela InnoDB.')
        if not pk: raise ValueError('Edição exige PK identificada.')
        if op not in ('INSERT','UPDATE','DELETE'): raise ValueError('Operação inválida.')
        for n,v in values.items():
            if n not in cols: raise ValueError('Campo inexistente.')
            c=cols[n]
            if c['GENERATION_EXPRESSION'] or 'auto_increment' in c['EXTRA'].lower() or (op=='UPDATE' and n in pk): raise ValueError('Campo protegido: '+n)
            if v is None and c['IS_NULLABLE']!='YES': raise ValueError('NULL não permitido.')
        if op!='INSERT' and set(key)!=set(pk): raise ValueError('Informe toda a chave primária.')
        if op!='DELETE' and not values: raise ValueError('Selecione ao menos um campo.')
        target=alvo(b,t); where=' AND '.join(q(n)+'=%s' for n in pk); keys=tuple(key[n] for n in pk) if op!='INSERT' else ()
        if op=='INSERT': return 'INSERT INTO '+target+' ('+', '.join(map(q,values))+') VALUES ('+', '.join(['%s']*len(values))+')',tuple(values.values())
        if op=='UPDATE': return 'UPDATE '+target+' SET '+', '.join(q(n)+'=%s' for n in values)+' WHERE '+where,tuple(values.values())+keys
        return 'DELETE FROM '+target+' WHERE '+where,keys
    def executar(self,b,t,op,values,key,original=None):
        sql,params=self.preparar(b,t,op,values,key)
        if not self.consulta("SELECT @@SESSION.foreign_key_checks AS ativo")[0]["ativo"]: raise ValueError("FOREIGN_KEY_CHECKS deve estar ativo.")
        self.conn.start_transaction()
        try:
            with self.conn.cursor(dictionary=True,buffered=True) as c:
                if op!='INSERT':
                    c.execute('SELECT * FROM '+alvo(b,t)+' WHERE '+' AND '.join(q(n)+'=%s' for n in key)+' FOR UPDATE',tuple(key.values()))
                    rows=c.fetchall()
                    if len(rows)!=1 or rows[0]!=original: raise ValueError('Registro mudou; atualize a listagem.')
                c.execute(sql,params); count=c.rowcount
                if count not in ((0,1) if op=='UPDATE' else (1,)): raise ValueError('Quantidade inesperada de linhas.')
            self.conn.commit(); return count
        except Exception:
            self.conn.rollback(); raise
