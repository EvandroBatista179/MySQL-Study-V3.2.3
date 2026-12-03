"""CLI local: diagnóstico real e UPDATE transacional simples. DDL apenas orientado."""
import argparse
import getpass
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from geradores import q, alvo
from manutencao import PK, DEPENDENCIAS, ids, troca_fk


def main(argv=None, senha=None, confirmar=None, plano=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('banco'); p.add_argument('tabela'); p.add_argument('atual'); p.add_argument('novo')
    p.add_argument('--executar',action='store_true',help='Autoriza solicitar confirmação de UPDATE simples')
    p.add_argument('--porta',type=int,default=3306)
    args=p.parse_args(argv); b,t=args.banco,args.tabela; target=alvo(b,t)
    if b.lower() in ('mysql','sys','information_schema','performance_schema'): raise ValueError('Schemas de sistema não suportados.')
    import mysql.connector
    conn=mysql.connector.connect(host='127.0.0.1',port=args.porta,user='root',password=senha if senha is not None else getpass.getpass('Senha root local: '),autocommit=True,connection_timeout=10)
    cur=conn.cursor(dictionary=True,buffered=True)
    def query(s,params=()):
        cur.execute(s,params); return cur.fetchall()
    def scalar(s,params=()): return next(iter(query(s,params)[0].values()))
    def table_info(s,n):
        rows=query('SELECT ENGINE,TABLE_TYPE FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s',(s,n))
        if len(rows)!=1 or rows[0]['ENGINE']!='InnoDB' or rows[0]['TABLE_TYPE']!='BASE TABLE': raise ValueError('Tabela inexistente ou não InnoDB: '+s+'.'+n)
    def rows(s,n,c,v,lock=False):
        return query(f'SELECT * FROM {alvo(s,n)} WHERE {q(c)}=%s'+(' FOR UPDATE' if lock else ''),(v,))
    def deps(s,n):return query(DEPENDENCIAS,(s,n))
    def outbound(s,n,c):
        return scalar('SELECT COUNT(*) FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND COLUMN_NAME=%s AND REFERENCED_TABLE_NAME IS NOT NULL',(s,n,c))
    def clean(s,n):
        if scalar('SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE EVENT_OBJECT_SCHEMA=%s AND EVENT_OBJECT_TABLE=%s',(s,n)): raise ValueError('Triggers não suportados: '+s+'.'+n)
        if scalar("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND (GENERATION_EXPRESSION <> '' OR EXTRA LIKE '%on update%')",(s,n)): raise ValueError('Colunas geradas ou automáticas de atualização não suportadas.')
    def snapshot(rs,col):
        return Counter(repr(sorted((k,v) for k,v in r.items() if k!=col)) for r in rs)
    def orphan(r):
        s,n,c=r['TABLE_SCHEMA'],r['TABLE_NAME'],r['COLUMN_NAME']; col=q(c)
        return scalar(f'SELECT COUNT(*) FROM {alvo(s,n)} x LEFT JOIN {target} y ON x.{col}=y.{q(pk)} WHERE x.{col} IS NOT NULL AND y.{q(pk)} IS NULL')
    logdir=Path.home()/'.mysql_study_auditoria'; logdir.mkdir(exist_ok=True)
    logfile=logdir/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid4().hex[:8]+'.jsonl')
    def log(event,**kw):
        with logfile.open('a',encoding='utf8') as f:
            f.write(json.dumps(dict(data=datetime.now().isoformat(),evento=event,banco=b,tabela=t,**kw),ensure_ascii=False,default=str)+'\n'); f.flush()
    try:
        if not scalar('SELECT @@SESSION.foreign_key_checks'): raise ValueError('FOREIGN_KEY_CHECKS deve estar ativo.')
        if not scalar('SELECT COUNT(*) FROM information_schema.SCHEMATA WHERE SCHEMA_NAME=%s',(b,)): raise ValueError('Banco inexistente.')
        table_info(b,t); clean(b,t)
        keys=query(PK,(b,t));
        if len(keys)!=1: raise ValueError('PK ausente ou composta: manutenção bloqueada.')
        pk=keys[0]['COLUMN_NAME']; old,new=ids(args.atual,args.novo,keys[0]['COLUMN_TYPE']); q(pk)
        if outbound(b,t,pk): raise ValueError('PK também é FK: cenário complexo bloqueado.')
        if len(rows(b,t,pk,old))!=1 or rows(b,t,pk,new): raise ValueError('ID original inexistente ou novo ID ocupado.')
        allrefs=deps(b,t); refs=[r for r in allrefs if r['REFERENCED_COLUMN_NAME']==pk]
        groups=Counter((r['TABLE_SCHEMA'],r['TABLE_NAME'],r['CONSTRAINT_NAME']) for r in allrefs)
        if len(refs)>1: raise ValueError('Múltiplas dependências: análise manual obrigatória.')
        restrictions=[]; counts=[]
        for r in refs:
            s,n,c=r['TABLE_SCHEMA'],r['TABLE_NAME'],r['COLUMN_NAME']
            if groups[(s,n,r['CONSTRAINT_NAME'])]!=1 or (s,n)==(b,t): raise ValueError('FK composta ou autorreferência: bloqueado.')
            table_info(s,n); clean(s,n)
            if any(z['REFERENCED_COLUMN_NAME']==c for z in deps(s,n)) or outbound(s,n,c)!=1: raise ValueError('Dependência indireta ou FK sobreposta: bloqueado.')
            if r['UPDATE_RULE'] not in ('CASCADE','RESTRICT','NO ACTION'): raise ValueError('Regra ON UPDATE não suportada.')
            if orphan(r): raise ValueError('Referências órfãs existentes: bloqueado.')
            count=scalar(f'SELECT COUNT(*) FROM {alvo(s,n)} WHERE {q(c)}=%s',(old,)); counts.append(count)
            if count and r['UPDATE_RULE']!='CASCADE': restrictions.append(r)
        print('PK:',pk,keys[0]['COLUMN_TYPE'],' | IDs:',old,'->',new)
        print('Dependências:',json.dumps(refs,ensure_ascii=False,default=str,indent=2),'\nRegistros dependentes:',counts)
        print('SQL previsto:',f'UPDATE {target} SET {q(pk)}={new} WHERE {q(pk)}={old};')
        cur.execute('SET SESSION information_schema_stats_expiry=0')
        print('Contador atual:',scalar('SELECT AUTO_INCREMENT FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s',(b,t)))
        log('diagnostico',pk=pk,antigo=old,novo=new,dependencias=refs,contagens=counts)
        if restrictions:
            r=restrictions[0]; s,n=r['TABLE_SCHEMA'],r['TABLE_NAME']; temp='fk_manut_'+uuid4().hex
            if scalar('SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=%s AND CONSTRAINT_NAME=%s',(s,temp)): raise ValueError('Nome temporário ocupado; reinicie diagnóstico.')
            ddl=query('SHOW CREATE TABLE '+alvo(s,n))[0]
            swap=troca_fk(r,temp); restore=troca_fk(r,temp,True)
            log('plano_manual',ddl_original=ddl,alterar=swap,restaurar=restore)
            if plano is not None: plano({'conferir': 'SHOW CREATE TABLE '+alvo(s,n)+';', 'alterar': swap, 'restaurar': restore})
            print('\nBLOQUEADO para execução automática: FK RESTRICT/NO ACTION com dados.\nBackup restaurável e janela exclusiva obrigatórios. Confira SHOW CREATE TABLE e execute separadamente, nunca como lote.\n1. Definição original:',ddl,'\n2. Alteração temporária (administrador):\n',swap,'\n3. Execute novamente este CLI com --executar para validar e atualizar com CASCADE.\n4. Mesmo se a atualização falhar, confira estado real e restaure a FK original:\n',restore,'\n5. Confira SHOW CREATE TABLE e ausência da FK temporária.\nNão reabra o SIGLI até concluir a recuperação.')
            return
        if not args.executar: print('Simulação concluída; nenhuma alteração.'); return
        if (confirmar() if confirmar is not None else input('Confirme backup restaurável, aplicações paradas e manutenção exclusiva (digite MANUTENCAO): '))!='MANUTENCAO': return
        conn.autocommit=False; conn.start_transaction()
        if deps(b,t)!=allrefs: raise ValueError('Metadados mudaram; reinicie diagnóstico.')
        parent=rows(b,t,pk,old,True)
        if len(parent)!=1 or rows(b,t,pk,new,True): raise ValueError('IDs mudaram; reinicie diagnóstico.')
        saved=[]
        for r in refs:
            s,n,c=r['TABLE_SCHEMA'],r['TABLE_NAME'],r['COLUMN_NAME']; before=rows(s,n,c,old,True)
            if rows(s,n,c,new,True) or (before and r['UPDATE_RULE']!='CASCADE'): raise ValueError('Dependências mudaram; reinicie diagnóstico.')
            saved.append(before)
        log('inicio_update',antigo=old,novo=new)
        cur.execute(f'UPDATE {target} SET {q(pk)}=%s WHERE {q(pk)}=%s',(new,old))
        if cur.rowcount!=1 or rows(b,t,pk,old) or snapshot(rows(b,t,pk,new),pk)!=snapshot(parent,pk): raise ValueError('Validação do pai falhou.')
        for r,before in zip(refs,saved):
            s,n,c=r['TABLE_SCHEMA'],r['TABLE_NAME'],r['COLUMN_NAME']
            if rows(s,n,c,old) or snapshot(rows(s,n,c,new),c)!=snapshot(before,c) or orphan(r): raise ValueError('Validação dos filhos falhou.')
        conn.commit(); log('commit_confirmado'); print('COMMIT confirmado. Dados e referências validados antes do commit. AUTO_INCREMENT não alterado.')
    except Exception as e:
        try: conn.rollback()
        except Exception: pass
        log('erro',codigo=getattr(e,'errno',None),mensagem=str(e)); raise
    finally:
        cur.close(); conn.close(); print('Auditoria:',logfile)

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('Operação interrompida:',e,'\nConfira o estado real do banco antes de repetir.'); raise SystemExit(1)
