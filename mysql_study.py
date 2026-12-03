import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import json,re,random
from pathlib import Path
from catalogo import COMANDOS
from importador import carregar,join_sql
from geradores import q,alvo,literal,tipo,coluna,merge
from manutencao import proteger_update, preflight, pk_importada

class App:
    def __init__(self,root):
        self.root=root; root.title('MySQL Study V3.2.3 | Laboratório SQL'); root.geometry('1200x800'); root.minsize(900,650)
        self.model=None; self.projects={}; self.path=Path.home()/'.mysql_study_v3.json'
        try: self.projects=json.loads(self.path.read_text(encoding='utf8'))
        except (OSError,ValueError): pass
        st=ttk.Style(); st.theme_use('clam'); st.configure('TButton',padding=7); st.configure('TNotebook.Tab',padding=(10,8)); st.configure('Accent.TButton',background='#167c68',foreground='white'); st.map('Accent.TButton',background=[('active','#116451')]); st.configure('Treeview',rowheight=26)
        top=tk.Frame(root,bg='#101f34',padx=20,pady=12); top.pack(fill='x'); tk.Label(top,text='MySQL Study V3.2.3',bg='#101f34',fg='#50d5c5',font=('Segoe UI',22,'bold')).pack(anchor='w'); tk.Label(top,text='SENAC • UC2 | Estudos SQL • Administração opcional',bg='#101f34',fg='white').pack(anchor='w')
        self.status=tk.StringVar(value='Nenhum SQL será executado automaticamente.'); ttk.Label(root,textvariable=self.status,padding=8).pack(side='bottom',fill='x')
        bar=ttk.Frame(root,padding=8); bar.pack(fill='x'); self.button(bar,'Importar / combinar arquivos',self.importar); self.button(bar,'Salvar projeto',self.salvar); self.button(bar,'Abrir projeto',self.abrir); self.button(bar,'Novo contexto',self.novo)
        self.info=tk.StringVar(value='Modo manual'); ttk.Label(bar,textvariable=self.info).pack(side='left',padx=10)
        self.banco=tk.StringVar(value='estudo_mysql'); self.tabela=tk.StringVar(value='alunos'); self.campo=tk.StringVar(value='id_aluno'); params=ttk.Frame(root,padding=8); params.pack(fill='x'); self.cb=[]; self.field_combos={}
        for i,(name,var) in enumerate(zip(('Banco','Tabela','Campo'),(self.banco,self.tabela,self.campo))):
            f=ttk.Frame(params); f.pack(side='left',fill='x',expand=True,padx=4); ttk.Label(f,text=name).pack(anchor='w'); c=ttk.Combobox(f,textvariable=var); c.pack(fill='x'); self.cb.append(c)
        self.cb[1].bind('<<ComboboxSelected>>',lambda e:self.campos()); self.tabela.trace_add('write',lambda *_:self.campos(False))
        self.nb=ttk.Notebook(root); self.nb.pack(fill='both',expand=True,padx=10,pady=5)
        self.catalogo(); self.explorador(); self.der(); self.select_page(); self.ddl_page(); self.dml_page(); self.maintenance_page(); self.estudos();
        from administracao_gui import Painel
        self.connected=Painel(self)
        self.button(bar,'Abrir administração',lambda:self.nb.select(self.connected.p))
        for v in (self.banco,self.tabela,self.campo): v.trace_add('write',lambda *_:self.render_catalogo())
        self.render_catalogo()
    def button(self,p,t,fn): ttk.Button(p,text=t,command=fn).pack(side='left',padx=3)
    def page(self,t): f=ttk.Frame(self.nb,padding=10); self.nb.add(f,text=t); return f
    def guard(self,fn):
        try: return fn()
        except Exception as e: messagebox.showerror('MySQL Study',str(e),parent=self.root)
    def output(self,p,report_only=False):
        bar=ttk.Frame(p); bar.pack(side='bottom',fill='x',pady=5)
        txt=tk.Text(p,bg='#101f34',fg='#dcece9',font=('Consolas',12),height=8,wrap='word',padx=10,pady=10); txt.pack(fill='both',expand=True,pady=5); txt.configure(state='disabled'); txt.tag_config('kw',foreground='#72d9ff'); txt.tag_config('str',foreground='#f4cf82'); txt.report_only=report_only
        if report_only:
            ttk.Label(bar,text='Painel de diagnóstico — use a janela de manutenção para copiar SQL individual.').pack(side='left')
        else:
            self.button(bar,'Clique para copiar o comando',lambda:self.copiar(txt)); self.button(bar,'Exportar SQL',lambda:self.exportar(txt))
        return txt
    def show(self,txt,s):
        txt.configure(state='normal'); txt.delete('1.0','end'); txt.insert('1.0',s)
        for m in re.finditer(r"'(?:''|[^'])*'|\b(?:SELECT|FROM|WHERE|CREATE|TABLE|DATABASE|INSERT|INTO|VALUES|UPDATE|SET|ALTER|ADD|JOIN|INNER|LEFT|ON|PRIMARY|KEY|FOREIGN|REFERENCES|NOT|NULL|ORDER|BY|LIMIT|SHOW|DESCRIBE|COMMIT|ROLLBACK|DELETE|AND|AS|GROUP|COUNT|UNIQUE)\b",s,re.I): txt.tag_add('str' if m.group().startswith("'") else 'kw',f'1.0+{m.start()}c',f'1.0+{m.end()}c')
        txt.configure(state='disabled')
    def copiar(self,txt):
        if getattr(txt,'report_only',False):
            messagebox.showinfo('Relatório','Este painel contém diagnóstico, não SQL executável. Use o plano de manutenção para copiar um comando individual.'); return
        s=txt.get('1.0','end-1c');
        if not s.strip(): return
        if re.search(r'\b(?:DELETE|UPDATE|DROP|ALTER|INSERT|CREATE|GRANT|REVOKE|COMMIT|TRUNCATE|RENAME|CALL|ANALYZE)\b',s,re.I) and not messagebox.askyesno('Revisão','O SQL pode alterar dados ou estruturas. Revise antes de executar. Copiar?'): return
        self.root.clipboard_clear(); self.root.clipboard_append(s); self.root.update_idletasks(); self.status.set('Comando copiado com sucesso!')
    def exportar(self,txt):
        if getattr(txt,'report_only',False):
            messagebox.showinfo('Relatório','Este painel não pode ser exportado como SQL. Use o plano de manutenção.'); return
        s=txt.get('1.0','end-1c'); p=filedialog.asksaveasfilename(defaultextension='.sql',filetypes=[('SQL','*.sql')]);
        if p: self.guard(lambda:Path(p).write_text(s+'\n',encoding='utf8')); self.status.set('Confira o arquivo exportado antes de executar.')
    def catalogo(self):
        p=self.page('Catálogo SQL'); left=ttk.Frame(p); left.pack(side='left',fill='y',padx=(0,10)); right=ttk.Frame(p); right.pack(side='left',fill='both',expand=True); self.search=tk.StringVar(); self.cat=tk.StringVar(value='Todas'); ttk.Entry(left,textvariable=self.search).pack(fill='x'); ttk.Combobox(left,textvariable=self.cat,values=['Todas']+list(dict.fromkeys(c[0] for c in COMANDOS)),state='readonly').pack(fill='x',pady=5); lf=ttk.Frame(left); lf.pack(fill='both',expand=True); self.lst=tk.Listbox(lf,width=38,exportselection=False); sb=ttk.Scrollbar(lf,command=self.lst.yview); self.lst.configure(yscrollcommand=sb.set); sb.pack(side='right',fill='y'); self.lst.pack(fill='both',expand=True); self.lst.bind('<<ListboxSelect>>',lambda e:self.render_catalogo()); self.desc=ttk.Label(right,wraplength=650,justify='left',font=('Segoe UI',11)); self.desc.pack(fill='x',pady=6); self.catout=self.output(right); self.search.trace_add('write',lambda *_:self.filtrar()); self.cat.trace_add('write',lambda *_:self.filtrar()); self.filtrar()
    def filtrar(self):
        self.items=[c for c in COMANDOS if (self.cat.get()=='Todas' or c[0]==self.cat.get()) and self.search.get().casefold() in ' '.join(c).casefold()]; self.lst.delete(0,'end');
        for c in self.items:self.lst.insert('end',c[1])
        if self.items:self.lst.selection_set(0)
        self.render_catalogo()
    def render_catalogo(self):
        i=self.lst.curselection();
        if not i: self.show(self.catout,''); self.desc.configure(text='Nenhum comando.'); return
        c=self.items[i[0]]; self.desc.configure(text=c[1]+'\n'+c[3]+'\nTipo: '+c[4]); vals=dict(banco=self.banco.get(),tabela=self.tabela.get(),campo=self.campo.get())
        try:
            for k,v in vals.items():
                if '{'+k+'}' in c[2]: q(v)
            self.show(self.catout,c[2].format(**vals))
        except ValueError as e:self.show(self.catout,''); self.desc.configure(text=str(e))
    def campos(self,reset=True):
        if not self.model:return
        cs=list(self.model['tabelas'].get(self.tabela.get(),{}).get('campos',{})); self.cb[2]['values']=cs
        if reset or self.campo.get() not in cs:self.campo.set(cs[0] if cs else '')
    def importar(self):
        paths=filedialog.askopenfilenames(filetypes=[('Estruturas','*.sql *.erd *.graphml')]);
        if not paths:return
        def run():
            m=None
            for p in sorted(paths,key=lambda p: {'.sql':0,'.erd':1,'.graphml':2}.get(Path(p).suffix.lower(),3)):
                x=carregar(p,m['banco'] if m else '')
                if not x['banco']:
                    n=simpledialog.askstring('Banco','Nome do banco importado:');
                    if not n:return
                    q(n); x['banco']=n
                m=merge(m,x)
            self.load(m)
        self.guard(run)
    def load(self,m):
        self.model=m; self.banco.set(m['banco']); ts=sorted(m['tabelas']); self.cb[0]['values']=[m['banco']]; self.cb[1]['values']=ts; self.tabela.set(ts[0]); self.campos(); self.info.set(f"{len(ts)} tabelas • {sum(len(t['campos']) for t in m['tabelas'].values())} campos • {len(m['relacoes'])} FKs detalhadas"); self.refresh_tree(); self.draw(); self.refresh_select(); self.refresh_join()
    def salvar(self):
        if not self.model:return messagebox.showinfo('Projeto','Importe uma estrutura primeiro.')
        n=simpledialog.askstring('Projeto','Nome do projeto:',initialvalue=self.model['banco']);
        if n:
            def run(): self.projects[n]=self.model; self.path.write_text(json.dumps(self.projects,ensure_ascii=False,indent=2),encoding='utf8'); self.status.set('Projeto salvo localmente.')
            self.guard(run)
    def abrir(self):
        w=tk.Toplevel(self.root); w.title('Projetos locais'); l=tk.Listbox(w,width=45); l.pack(padx=12,pady=12); names=list(self.projects)
        for n in names:l.insert('end',n)
        def go():
            if l.curselection():self.load(self.projects[names[l.curselection()[0]]]); w.destroy()
        ttk.Button(w,text='Abrir selecionado',command=go).pack(pady=8)
    def novo(self):
        self.model=None; self.info.set('Modo manual');
        for c in self.cb:c['values']=[]
        self.banco.set('estudo_mysql'); self.tabela.set('alunos'); self.campo.set('id_aluno'); self.refresh_tree(); self.draw(); self.refresh_select(); self.refresh_join()
    def explorador(self):
        p=self.page('Estrutura'); self.tree=ttk.Treeview(p,columns=('tipo','def'),show='tree headings'); self.tree.heading('#0',text='Tabela / campo'); self.tree.heading('tipo',text='Tipo'); self.tree.heading('def',text='Definição / restrição'); self.tree.column('#0',width=210); self.tree.column('tipo',width=120); self.tree.column('def',width=570); self.tree.pack(fill='both',expand=True)
    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        if self.model:
            for n,t in self.model['tabelas'].items():
                k=self.tree.insert('','end',text=n,open=True)
                for c,d in t['campos'].items():self.tree.insert(k,'end',text=c,values=(d['tipo'] or 'Não informado',d['definicao']))
                for r in t['restricoes']:self.tree.insert(k,'end',text='Restrição',values=('',r))
    def der(self):
        p=self.page('Diagrama / JOIN'); top=ttk.Frame(p); top.pack(fill='x'); self.rel=ttk.Combobox(top,state='readonly',width=60); self.rel.pack(side='left',fill='x',expand=True); self.button(top,'Gerar INNER JOIN',lambda:self.guard(self.make_join)); area=ttk.Frame(p); area.pack(fill='both',expand=True); self.canvas=tk.Canvas(area,bg='#eef3f8',height=230); sb=ttk.Scrollbar(area,command=self.canvas.yview); sb.pack(side='right',fill='y'); self.canvas.configure(yscrollcommand=sb.set); self.canvas.pack(side='left',fill='both',expand=True); self.canvas.bind('<Configure>',lambda e:self.draw()); self.joinout=self.output(p)
    def refresh_join(self):
        rs=self.model['relacoes'] if self.model else []; self.rel['values']=[r['origem']+' → '+r['destino']+' ('+', '.join(r['campos'])+')' for r in rs]; self.rel.set(self.rel['values'][0] if rs else 'Importe DDL para JOIN confirmado'); self.show(self.joinout,'')
    def make_join(self):
        if not self.model or self.rel.current()<0:raise ValueError('Selecione uma FK confirmada por DDL.')
        self.show(self.joinout,join_sql(self.model,self.model['relacoes'][self.rel.current()]))
    def draw(self):
        c=self.canvas;c.delete('all');
        if not self.model:return
        names=list(self.model['tabelas']); w=max(250,c.winfo_width()); cols=max(1,min(4,w//230)); pos={n:(20+(i%cols)*230,20+(i//cols)*190) for i,n in enumerate(names)}; c.configure(scrollregion=(0,0,w,40+((len(names)+cols-1)//cols)*190))
        links=[(r['origem'],r['destino'],False) for r in self.model['relacoes']]; links += [(a,b,True) for a,b in self.model['ligacoes'] if not any({a,b}=={x,y} for x,y,_ in links)]
        for a,b,d in links:
            if a in pos and b in pos:
                x,y=pos[a]; u,v=pos[b]; c.create_line(x+100,y+15,u+100,v+15,fill='#167c68',width=2,dash=(4,3) if d else (),arrow='last')
        for n,(x,y) in pos.items():
            fields=list(self.model['tabelas'][n]['campos']); c.create_rectangle(x,y,x+200,y+35+min(7,len(fields))*17,fill='white',outline='#21466f'); c.create_rectangle(x,y,x+200,y+28,fill='#21466f',outline=''); c.create_text(x+8,y+14,text=n,anchor='w',fill='white');
            for i,f in enumerate(fields[:7]):c.create_text(x+8,y+39+i*17,text=f,anchor='w',fill='#172b44')
            if len(fields)>7:c.create_text(x+190,y+14,text='…',fill='white')
    def field(self,p,label,default='',choices=None):
        f=ttk.Frame(p); f.pack(side='left',fill='x',expand=True,padx=3); ttk.Label(f,text=label).pack(anchor='w'); v=tk.StringVar(value=default); widget=ttk.Combobox(f,textvariable=v,values=choices or (),state='readonly' if choices else 'normal'); widget.pack(fill='x'); self.field_combos[str(v)]=widget; return v
    def select_page(self):
        p=self.page('SELECT visual'); ttk.Label(p,text='Escolha banco e tabela no topo. Selecione os campos (Ctrl para vários).').pack(anchor='w'); self.cols=tk.Listbox(p,selectmode='multiple',exportselection=False,height=5); self.cols.pack(fill='x'); f=ttk.Frame(p);f.pack(fill='x',pady=5); self.where=self.field(f,'Campo WHERE (opcional)'); self.op=self.field(f,'Operador','=',('=','!=','<','>','<=','>=','LIKE','IS NULL','IS NOT NULL')); self.val=self.field(f,'Valor',''); self.typ=self.field(f,'Tipo','Texto',('Texto','Número')); f=ttk.Frame(p);f.pack(fill='x'); self.order=self.field(f,'ORDER BY (opcional)'); self.direction=self.field(f,'Ordem','ASC',('ASC','DESC')); self.limit=self.field(f,'LIMIT (opcional)','10'); ttk.Button(p,text='Gerar SELECT',command=lambda:self.guard(self.make_select)).pack(anchor='w',pady=5); self.selectout=self.output(p); self.tabela.trace_add('write',lambda *_:self.refresh_select())
    def refresh_select(self):
        if not hasattr(self,'cols'):return
        self.cols.delete(0,'end');
        for c in (self.model['tabelas'].get(self.tabela.get(),{}).get('campos',{}) if self.model else []):self.cols.insert('end',c)
        self.where.set('');self.order.set('');self.show(self.selectout,'')
        cs=list(self.cols.get(0,'end'))
        for name in ('where','order','dc','uc','fkc'):
            if hasattr(self,name):
                v=getattr(self,name); self.field_combos[str(v)]['values']=cs
        if hasattr(self,'fkt'):
            self.field_combos[str(self.fkt)]['values']=list(self.model['tabelas']) if self.model else []
        if hasattr(self,'pairs'):
            self.pairs.clear(); self.dlist.delete(0,'end'); self.show(self.dmlout,'')
    def make_select(self):
        cols=[q(self.cols.get(i)) for i in self.cols.curselection()]; s='SELECT '+(', '.join(cols) or '*')+'\nFROM '+alvo(self.banco.get(),self.tabela.get());
        if self.where.get():s+='\nWHERE '+q(self.where.get())+' '+self.op.get()+('' if self.op.get().startswith('IS ') else ' '+literal(self.val.get(),self.typ.get()))
        if self.order.get():s+='\nORDER BY '+q(self.order.get())+' '+self.direction.get()
        if self.limit.get():
            if not self.limit.get().isdigit():raise ValueError('LIMIT deve ser inteiro não negativo.')
            s+='\nLIMIT '+self.limit.get()
        self.show(self.selectout,s+';')
    def ddl_page(self):
        p=self.page('Criar / alterar'); ttk.Label(p,text='Utilize um banco de testes. Os comandos apenas são gerados, não executados.').pack(anchor='w'); f=ttk.Frame(p);f.pack(fill='x'); self.button(f,'CREATE DATABASE',lambda:self.guard(lambda:self.show(self.ddlout,'CREATE DATABASE IF NOT EXISTS '+q(self.banco.get())+' CHARACTER SET utf8mb4;'))); self.button(f,'CREATE TABLE',lambda:self.guard(self.make_table)); self.button(f,'ALTER ADD COLUMN',lambda:self.guard(lambda:self.show(self.ddlout,'ALTER TABLE '+alvo(self.banco.get(),self.tabela.get())+' ADD COLUMN '+self.coldef()+';')))
        f=ttk.Frame(p);f.pack(fill='x',pady=4); self.cn=self.field(f,'Nome do campo','id'); self.ct=self.field(f,'Tipo SQL','INT'); self.flags=[tk.BooleanVar() for _ in range(4)]; f=ttk.Frame(p);f.pack(fill='x');
        for v,n in zip(self.flags,['NOT NULL','PRIMARY KEY','AUTO_INCREMENT','UNIQUE']):ttk.Checkbutton(f,text=n,variable=v).pack(side='left')
        self.defs=tk.Listbox(p,height=4);self.defs.pack(fill='x'); f=ttk.Frame(p);f.pack(fill='x');self.button(f,'Adicionar campo',lambda:self.guard(lambda:self.defs.insert('end',self.coldef())));self.button(f,'Remover campo',lambda:[self.defs.delete(i) for i in reversed(self.defs.curselection())]); f=ttk.Frame(p);f.pack(fill='x');self.fkc=self.field(f,'Campo FK');self.fkt=self.field(f,'Tabela referenciada');self.fkr=self.field(f,'Campo referenciado');self.button(f,'Gerar FK',lambda:self.guard(self.make_fk));self.ddlout=self.output(p)
    def coldef(self):return coluna(self.cn.get(),self.ct.get(),*[v.get() for v in self.flags])
    def make_table(self):
        ds=list(self.defs.get(0,'end'))
        if not ds:raise ValueError('Adicione campos primeiro.')
        if len({d.split('`')[1] for d in ds})!=len(ds) or sum('PRIMARY KEY' in d for d in ds)>1:raise ValueError('Campos duplicados ou múltiplas PKs. Este gerador aceita uma PK simples.')
        self.show(self.ddlout,'CREATE TABLE '+alvo(self.banco.get(),self.tabela.get())+' (\n    '+',\n    '.join(ds)+'\n) ENGINE=InnoDB;')
    def make_fk(self):self.show(self.ddlout,'ALTER TABLE '+alvo(self.banco.get(),self.tabela.get())+'\nADD FOREIGN KEY ('+q(self.fkc.get())+') REFERENCES '+alvo(self.banco.get(),self.fkt.get())+' ('+q(self.fkr.get())+')\nON DELETE RESTRICT ON UPDATE RESTRICT;')
    def dml_page(self):
        p=self.page('INSERT / UPDATE'); ttk.Label(p,text='Adicione pares campo/valor. UPDATE exige uma condição de igualdade.').pack(anchor='w'); f=ttk.Frame(p);f.pack(fill='x');self.dc=self.field(f,'Campo');self.dv=self.field(f,'Valor');self.dt=self.field(f,'Tipo','Texto',('Texto','Número','NULL'));self.pairs=[];self.dlist=tk.Listbox(p,height=5);self.dlist.pack(fill='x'); f=ttk.Frame(p);f.pack(fill='x');self.button(f,'Adicionar valor',lambda:self.guard(self.add_pair));self.button(f,'Limpar valores',lambda:(self.pairs.clear(),self.dlist.delete(0,'end'))); f=ttk.Frame(p);f.pack(fill='x');self.uc=self.field(f,'Campo WHERE');self.uv=self.field(f,'Valor WHERE');self.ut=self.field(f,'Tipo WHERE','Número',('Texto','Número'));f=ttk.Frame(p);f.pack(fill='x');self.button(f,'Gerar INSERT',lambda:self.guard(lambda:self.make_dml(False)));self.button(f,'Gerar UPDATE',lambda:self.guard(lambda:self.make_dml(True)));self.dmlout=self.output(p)
    def add_pair(self):
        c=q(self.dc.get());v=literal(self.dv.get(),self.dt.get());
        if any(a==c for a,b in self.pairs):raise ValueError('Campo já adicionado.')
        self.pairs.append((c,v));self.dlist.insert('end',c+' = '+v)
    def make_dml(self,update):
        if not self.pairs:raise ValueError('Adicione valores.')
        if update:
            proteger_update(self.model,self.banco.get(),self.tabela.get(),self.pairs)
            if self.uc.get() not in self.model['tabelas'][self.tabela.get()]['campos']: raise ValueError('Campo WHERE inexistente.')
        a=alvo(self.banco.get(),self.tabela.get()); s='UPDATE '+a+'\nSET '+', '.join(c+' = '+v for c,v in self.pairs)+'\nWHERE '+q(self.uc.get())+' = '+literal(self.uv.get(),self.ut.get()) if update else 'INSERT INTO '+a+' ('+', '.join(c for c,v in self.pairs)+')\nVALUES ('+', '.join(v for c,v in self.pairs)+')'; self.show(self.dmlout,s+';')
    def maintenance_page(self):
        p=self.page('Manutenção de IDs')
        ttk.Label(p,text='Manutenção excepcional de PK — modo de consulta offline',font=('Segoe UI',13,'bold')).pack(anchor='w')
        ttk.Label(p,text='Selecione banco, tabela e campo PK no topo. Gere as consultas de diagnóstico.\nPara consultar o servidor e executar casos simples, use administracao_ids.py no terminal.\nALTER TABLE permanece uma etapa manual, com backup e manutenção exclusiva.',justify='left',wraplength=850).pack(anchor='w',pady=8)
        f=ttk.Frame(p); f.pack(fill='x'); self.oldid=self.field(f,'ID atual','7'); self.newid=self.field(f,'Novo ID','4')
        f=ttk.Frame(p); f.pack(fill='x'); self.button(f,'Gerar diagnóstico',lambda:self.guard(self.maintenance_preview))
        self.maintout=self.output(p)
        for v in (self.banco,self.tabela,self.campo,self.oldid,self.newid): v.trace_add('write',lambda *_:self.show(self.maintout,''))
    def maintenance_preview(self):
        b,t,c=self.banco.get(),self.tabela.get(),self.campo.get()
        pk=pk_importada(self.model,b,t)
        if pk is not None and pk!=[c]: raise ValueError('Selecione a chave primária simples da tabela.')
        self.show(self.maintout,preflight(b,t,c,self.oldid.get(),self.newid.get()))
    def estudos(self):
        p=self.page('Estudos'); inner=ttk.Notebook(p);inner.pack(fill='both',expand=True);g=ttk.Frame(inner,padding=12);inner.add(g,text='Glossário'); text=tk.Text(g,wrap='word',font=('Segoe UI',11));text.pack(fill='both',expand=True);text.insert('end','\n\n'.join(k+' — '+v for k,v in [('PK','Identifica unicamente cada linha.'),('FK','Referencia uma chave de outra tabela ou da própria tabela.'),('UNIQUE','Impede duplicação de valores não nulos.'),('CHECK','Valida uma condição no banco.'),('DDL','Define estruturas: CREATE, ALTER, DROP.'),('DML','Manipula dados: INSERT, UPDATE, DELETE.'),('ACID','Atomicidade, consistência, isolamento e durabilidade.'),('COMMIT','Confirma alterações pendentes.'),('ROLLBACK','Desfaz alterações transacionais pendentes; não desfaz DDL com commit implícito.'),('JOIN','Combina linhas segundo uma condição.'),('Menor privilégio','Conceder somente as permissões necessárias.') ]));text.configure(state='disabled'); e=ttk.Frame(inner,padding=12);inner.add(e,text='Laboratório');
        self.labchecks=[]
        for t in ['Criar estudo_mysql pelo catálogo','Criar alunos e matriculas','Inserir aluno fictício','Consultar estrutura e registros','Executar exercício de ROLLBACK na mesma sessão','Conferir chaves estrangeiras no DBeaver','Consultar SHOW GRANTS'] :
            v=tk.BooleanVar(); self.labchecks.append(v); ttk.Checkbutton(e,text=t,variable=v).pack(anchor='w',pady=6)
        z=ttk.Frame(inner,padding=12);inner.add(z,text='Questionário'); self.questions=[('Qual comando lista tabelas?', ['SHOW TABLES','SHOW DATABASES','COMMIT'],0),('Qual restrição relaciona tabelas?',['CHECK','FOREIGN KEY','DEFAULT'],1),('Qual comando desfaz alterações pendentes?',['COMMIT','INSERT','ROLLBACK'],2),('Qual tipo é indicado para valores monetários?',['FLOAT','DECIMAL','TEXT'],1),('Qual comando mostra privilégios?',['SHOW GRANTS','DESCRIBE','SELECT VERSION()'],0),('Qual comando consulta dados?',['DROP','ALTER','SELECT'],2),('Qual restrição evita CPF duplicado?',['UNIQUE','DEFAULT','CHECK'],0),('Qual operação combina tabelas?',['JOIN','COMMIT','COUNT'],0)];self.qi=0;self.score=0;self.answered=False;self.question=ttk.Label(z,wraplength=650,font=('Segoe UI',13));self.question.pack(anchor='w');self.answer=tk.IntVar(value=-1);self.rad=[]
        for i in range(3):r=ttk.Radiobutton(z,variable=self.answer,value=i);r.pack(anchor='w',pady=6);self.rad.append(r)
        self.feedback=ttk.Label(z);self.feedback.pack(anchor='w');f=ttk.Frame(z);f.pack(anchor='w');self.button(f,'Responder',self.respond);self.button(f,'Próxima',self.nextq);self.button(f,'Reiniciar',self.restart);self.displayq()
    def displayq(self):
        t,opts,_=self.questions[self.qi];self.question.configure(text=f'{self.qi+1}/{len(self.questions)} — {t}');self.answer.set(-1);self.answered=False;self.feedback.configure(text='');
        for r,o in zip(self.rad,opts):r.configure(text=o)
    def respond(self):
        if self.answered or self.answer.get()<0:return
        self.answered=True;_,opts,a=self.questions[self.qi];ok=self.answer.get()==a;self.score+=int(ok);self.feedback.configure(text=('Correto! ' if ok else 'Resposta: '+opts[a]+'. ')+f'Pontuação: {self.score}')
    def nextq(self):
        if not self.answered:return
        if self.qi+1<len(self.questions):self.qi+=1;self.displayq()
        else:messagebox.showinfo('Resultado',f'{self.score}/{len(self.questions)} acertos')
    def restart(self):self.qi=0;self.score=0;self.displayq()
if __name__=='__main__':
    root=tk.Tk();App(root);root.mainloop()
