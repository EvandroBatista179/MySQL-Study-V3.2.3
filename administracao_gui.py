"""Painel conectado opcional. Não executa SQL livre nem DDL automático."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
from datetime import datetime
from uuid import uuid4
from editor_registros import Banco, converter
from manutencao import DEPENDENCIAS
from geradores import alvo
from administracao_ids import main as ids_main

class Painel:
    def __init__(self, app):
        self.app=app; self.conn=None; self.db=None; self.rows=[]; self.cols={}; self.pk=[]; self.context=None
        p=app.page('MySQL conectado'); self.p=p
        f=ttk.Frame(p); f.pack(fill='x'); self.user=app.field(f,'Usuário','root'); self.port=app.field(f,'Porta local','3306'); self.mode=app.field(f,'Modo','Consulta',('Consulta','Administração')); app.button(f,'Conectar',self.safe(self.connect)); app.button(f,'Desconectar',self.close)
        f=ttk.Frame(p); f.pack(fill='x'); self.schema=ttk.Combobox(f,state='readonly'); self.schema.pack(side='left',fill='x',expand=True); self.table=ttk.Combobox(f,state='readonly'); self.table.pack(side='left',fill='x',expand=True); self.schema.bind('<<ComboboxSelected>>',self.safe(self.tables)); self.table.bind('<<ComboboxSelected>>',self.safe(self.refresh)); app.button(f,'Atualizar',self.safe(self.refresh)); app.button(f,'DDL / FKs',self.safe(self.metadata))
        f=ttk.Frame(p); f.pack(fill='x');
        for op in ('INSERT','UPDATE','DELETE'): app.button(f,op,self.safe(lambda op=op:self.edit(op)))
        app.button(f,'Manutenção de ID',self.safe(self.maint)); app.button(f,'AUTO_INCREMENT',self.safe(self.counter)); app.button(f,'Auditoria',self.safe(self.audit)); app.button(f,'Backup / recuperação',self.backup)
        area=ttk.Frame(p); area.pack(fill='both',expand=True); self.tree=ttk.Treeview(area,show='headings',height=7); y=ttk.Scrollbar(area,command=self.tree.yview); x=ttk.Scrollbar(area,orient='horizontal',command=self.tree.xview); self.tree.configure(yscrollcommand=y.set,xscrollcommand=x.set); y.pack(side='right',fill='y'); x.pack(side='bottom',fill='x'); self.tree.pack(fill='both',expand=True)
        self.out=app.output(p, report_only=True); app.show(self.out,'Conexão opcional a 127.0.0.1. Até 100 registros por tabela. Nenhum SQL livre será executado.')
    def safe(self,fn):
        def run(*a):
            try:return fn()
            except Exception as e:messagebox.showerror('MySQL',str(e),parent=self.p)
        return run
    def close(self):
        if self.conn:self.conn.close()
        self.conn=self.db=None; self.context=None; self.rows=[]; self.schema.set(''); self.table.set(''); self.schema['values']=[]; self.table['values']=[]; self.tree.delete(*self.tree.get_children()); self.app.show(self.out,'Desconectado.')
    def connect(self):
        import mysql.connector
        mode=self.mode.get(); user=self.user.get(); port=int(self.port.get())
        if mode not in ('Consulta','Administração'):raise ValueError('Modo inválido.')
        password=simpledialog.askstring('Conexão local','Senha MySQL:',show='*',parent=self.p)
        if password is None:return
        self.close(); self.conn=mysql.connector.connect(host='127.0.0.1',port=port,user=user,password=password,autocommit=True,connection_timeout=10); self.db=Banco(self.conn); self.connected_mode=mode; self.connected_user=user; self.connected_port=port
        self.schema['values']=self.db.schemas(); self.app.show(self.out,'Conectado em modo '+mode+'. Selecione banco e tabela.')
    def tables(self):
        self.context=None; self.rows=[]; self.tree.delete(*self.tree.get_children()); self.table.set(''); self.table['values']=[r['TABLE_NAME'] for r in self.db.tabelas(self.schema.get())]
    def refresh(self):
        self.context=None; self.rows=[]; self.tree.delete(*self.tree.get_children()); b,t=self.schema.get(),self.table.get(); self.info,self.cols,self.pk=self.db.estrutura(b,t); self.rows=self.db.registros(b,t); self.tree['columns']=list(self.cols)
        for n in self.cols:self.tree.heading(n,text=n+(' [PK]' if n in self.pk else '')); self.tree.column(n,width=135)
        for i,r in enumerate(self.rows): self.tree.insert('','end',iid=str(i),values=[str(r[n]) if r[n] is not None else 'NULL' for n in self.cols])
        self.context=(b,t); self.app.show(self.out,f'{b}.{t} | {len(self.rows)} registros exibidos (limite 100) | PK: {", ".join(self.pk) or "ausente"}')
    def target(self,admin=False):
        if not self.db or self.context!=(self.schema.get(),self.table.get()):raise ValueError('Conecte e selecione uma tabela.')
        if admin and self.connected_mode!='Administração':raise ValueError('Reconecte no modo Administração.')
        return self.context
    def metadata(self):
        b,t=self.target(); self.app.show(self.out,str(self.db.consulta('SHOW CREATE TABLE '+alvo(b,t)))+'\n\nDependências de entrada:\n'+json.dumps(self.db.consulta(DEPENDENCIAS,(b,t)),indent=2,default=str,ensure_ascii=False))
    def edit(self,op):
        b,t=self.target(True); original=None; key={}
        if op!='INSERT':
            sel=self.tree.selection()
            if len(sel)!=1:raise ValueError('Selecione exatamente um registro.')
            original=self.rows[int(sel[0])]; key={n:original[n] for n in self.pk}
        values={}
        if op!='DELETE':
            w=tk.Toplevel(self.p); w.title(op+' — '+t); w.transient(self.p); w.grab_set(); w.geometry('700x480')
            canvas=tk.Canvas(w); sb=ttk.Scrollbar(w,command=canvas.yview); canvas.configure(yscrollcommand=sb.set); sb.pack(side='right',fill='y'); canvas.pack(fill='both',expand=True); f=ttk.Frame(canvas); canvas.create_window((0,0),window=f,anchor='nw'); f.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); controls={}
            for n,c in self.cols.items():
                if c['GENERATION_EXPRESSION'] or 'auto_increment' in c['EXTRA'].lower() or (op=='UPDATE' and n in self.pk):continue
                use=tk.BooleanVar(); null=tk.BooleanVar(); val=tk.StringVar(value='' if original is None or original[n] is None else str(original[n])); row=ttk.Frame(f); row.pack(fill='x',pady=3); ttk.Checkbutton(row,text=n+' ('+c['COLUMN_TYPE']+')',variable=use,width=32).pack(side='left'); ttk.Entry(row,textvariable=val,width=30).pack(side='left'); ttk.Checkbutton(row,text='NULL',variable=null).pack(side='left'); controls[n]=(use,null,val)
            def accept():
                values.update({n:converter(v.get(),self.cols[n],nu.get()) for n,(u,nu,v) in controls.items() if u.get()}); w.destroy()
            ttk.Button(w,text='Preparar SQL (marque os campos)',command=self.safe(accept)).pack(pady=8); self.p.wait_window(w)
            if not values:return
        sql,params=self.db.preparar(b,t,op,values,key); self.app.show(self.out,'Modelo parametrizado (não colar diretamente no Workbench):\n'+sql+'\n\nParâmetros: '+repr(params))
        if not messagebox.askyesno('Confirmação',sql+'\n\nExecutar operação real? DELETE pode propagar conforme as FKs.',parent=self.p):return
        logdir=Path.home()/'.mysql_study_auditoria'; logdir.mkdir(exist_ok=True)
        logpath=logdir/('editor-'+uuid4().hex+'.jsonl')
        def log(event,**extra):
            with logpath.open('a',encoding='utf8') as fp: fp.write(json.dumps(dict(data=datetime.now().isoformat(),evento=event,banco=b,tabela=t,operacao=op,campos=list(values),**extra),ensure_ascii=False)+'\n')
        log('inicio')
        try: count=self.db.executar(b,t,op,values,key,original)
        except Exception as e:
            log('falha_ou_commit_incerto',codigo=getattr(e,'errno',None)); raise
        log('commit_confirmado',linhas=count); self.refresh(); self.app.show(self.out,sql+'\nCOMMIT confirmado. Linhas afetadas: '+str(count)+'\nAuditoria: '+str(logpath))
    def maint(self):
        b,t=self.target(True)
        if self.connected_user!='root':raise ValueError('Rotina legada de IDs exige root local; utilize somente em laboratório.')
        old=simpledialog.askstring('Manutenção','ID atual:',parent=self.p); new=simpledialog.askstring('Manutenção','Novo ID:',parent=self.p)
        if old is None or new is None:return
        password=simpledialog.askstring('Manutenção','Senha root local:',show='*',parent=self.p)
        if password is None:return
        args=[b,t,old,new,'--porta',str(self.connected_port)]
        commands={}
        def run(execute=False):
            buf=StringIO()
            try:
                with redirect_stdout(buf):ids_main(args+(['--executar'] if execute else []),senha=password,plano=commands.update,confirmar=lambda:'MANUTENCAO' if simpledialog.askstring('Confirmação','Backup restaurável, aplicações paradas e manutenção exclusiva? Digite MANUTENCAO:',parent=self.p)=='MANUTENCAO' else '')
            finally:self.app.show(self.out,buf.getvalue())
        run()
        if commands:
            self.plan_window(commands)
            return
        if 'Simulação concluída' in self.out.get('1.0','end') and messagebox.askyesno('Diagnóstico','Executar UPDATE real após nova validação?',parent=self.p):run(True)
    def plan_window(self, commands):
        w=tk.Toplevel(self.p); w.title('Plano de manutenção — V3.2.3'); w.geometry('930x560'); w.transient(self.p); w.grab_set()
        ttk.Label(w,text='Backup restaurável e manutenção exclusiva obrigatórios.\nGuarde o SQL de restauração antes de alterar a FK.',wraplength=850).pack(fill='x',padx=12,pady=10)
        steps=[('1 — Conferir estrutura atual','conferir','Execute no Workbench e confirme a FK original.'),
               ('2 — Alteração temporária (CASCADE)','alterar','Guarde primeiro o SQL da etapa 4. Execute este ALTER e confira a FK.'),
               ('3 — Atualizar o ID pelo programa',None,'Não execute a restauração ainda. Feche esta janela, repita Manutenção de ID com os mesmos IDs e autorize o UPDATE após o diagnóstico CASCADE.'),
               ('4 — Restaurar FK original','restaurar','Após a tentativa do UPDATE, confira o estado real e restaure a FK se ainda for temporária.'),
               ('5 — Conferir estrutura final','conferir','Confirme o nome original e as regras RESTRICT. Valide os dados e referências órfãs.')]
        labels=[s[0] for s in steps]; selected=tk.StringVar(master=w,value=labels[0]); status=tk.StringVar(master=w); hint=tk.StringVar(master=w)
        cb=ttk.Combobox(w,textvariable=selected,values=labels,state='readonly'); cb.pack(fill='x',padx=12)
        ttk.Label(w,textvariable=hint,wraplength=860).pack(fill='x',padx=12,pady=8)
        txt=tk.Text(w,wrap='word',height=10,font=('Consolas',11),bg='#101f34',fg='#dcece9',insertbackground='white',padx=10,pady=10); txt.pack(fill='both',expand=True,padx=12,pady=8)
        def current_sql():
            _,key,_=steps[labels.index(selected.get())]
            return commands[key] if key else ''
        def render(*_):
            _,key,description=steps[labels.index(selected.get())]; hint.set(description); status.set('')
            txt.configure(state='normal'); txt.delete('1.0','end'); txt.insert('1.0',current_sql() if key else 'Etapa executada pelo módulo administrativo, não pelo Workbench.'); txt.configure(state='disabled')
            copy_btn.configure(state='normal' if key else 'disabled'); export_btn.configure(state='normal' if key else 'disabled')
        def copy():
            sql=current_sql()
            if not sql: return
            if sql.lstrip().upper().startswith('ALTER ') and not messagebox.askyesno('Revisão','Copiar este comando de manutenção estrutural?',parent=w): return
            try:
                w.clipboard_clear(); w.clipboard_append(sql); w.update_idletasks()
                status.set('SQL individual copiado com sucesso!')
                messagebox.showinfo('Cópia concluída','Somente o comando selecionado foi copiado.',parent=w)
            except tk.TclError as exc: messagebox.showerror('Área de transferência',str(exc),parent=w)
        def export():
            sql=current_sql()
            if not sql:return
            path=filedialog.asksaveasfilename(parent=w,defaultextension='.sql',filetypes=[('SQL','*.sql')])
            if path:
                try: Path(path).write_text(sql+'\n',encoding='utf8'); status.set('SQL individual exportado.')
                except OSError as exc: messagebox.showerror('Exportação',str(exc),parent=w)
        bar=ttk.Frame(w); bar.pack(fill='x',padx=12,pady=8)
        copy_btn=ttk.Button(bar,text='Copiar somente este SQL',command=copy); copy_btn.pack(side='left',padx=3)
        export_btn=ttk.Button(bar,text='Exportar somente este SQL',command=export); export_btn.pack(side='left',padx=3)
        ttk.Button(bar,text='Fechar',command=w.destroy).pack(side='left',padx=3)
        ttk.Label(w,textvariable=status).pack(anchor='w',padx=12,pady=6)
        selected.trace_add('write',render); render()
    def counter(self):
        b,t=self.target(); old=self.db.consulta('SELECT @@SESSION.information_schema_stats_expiry AS v')[0]['v']
        try:
            with self.conn.cursor() as c:c.execute('SET SESSION information_schema_stats_expiry=0')
            result=self.db.consulta('SELECT AUTO_INCREMENT FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s',(b,t))
        finally:
            with self.conn.cursor() as c:c.execute('SET SESSION information_schema_stats_expiry=%s',(old,))
        self.app.show(self.out,str(result)+'\nLacunas são normais. Ajuste manual somente em manutenção.')
    def audit(self):
        p=filedialog.askopenfilename(initialdir=Path.home()/'.mysql_study_auditoria',filetypes=[('Auditoria','*.jsonl')]);
        if p:self.app.show(self.out,Path(p).read_text(encoding='utf8'))
    def backup(self):
        self.app.show(self.out,'Backup: use mysqldump ou exportação do Workbench, em arquivo fora do Git.\nVerifique restauração em banco descartável antes da manutenção.\nDDL temporário: execute separadamente o plano gerado, valide SHOW CREATE TABLE e restaure a FK mesmo se o UPDATE falhar.\nNunca desative FOREIGN_KEY_CHECKS.\nNão existe backup ou recuperação automática nesta versão.')
