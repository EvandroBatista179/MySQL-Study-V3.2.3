import unittest
import tkinter as tk
from tkinter import ttk
from unittest.mock import patch
from administracao_gui import Painel

class TestPlanoVisual(unittest.TestCase):
    def test_selecao_copia_e_etapa_sem_sql(self):
        try: root=tk.Tk()
        except tk.TclError: self.skipTest('Ambiente gráfico indisponível')
        try:
            p=Painel.__new__(Painel); p.p=ttk.Frame(root); p.p.pack()
            plan={'conferir':'SHOW CREATE TABLE `lab`.`vendas`;', 'alterar':'ALTER TABLE `lab`.`vendas` DROP FOREIGN KEY `fk`;', 'restaurar':'ALTER TABLE `lab`.`vendas` ADD CONSTRAINT `fk` FOREIGN KEY (`id`) REFERENCES `lab`.`clientes` (`id`);'}
            p.plan_window(plan); root.update()
            w=next(x for x in p.p.winfo_children() if isinstance(x,tk.Toplevel))
            cb=next(x for x in w.winfo_children() if isinstance(x,ttk.Combobox))
            txt=next(x for x in w.winfo_children() if isinstance(x,tk.Text))
            bar=next(x for x in w.winfo_children() if isinstance(x,ttk.Frame))
            copy=bar.winfo_children()[0]
            with patch('administracao_gui.messagebox.showinfo'),patch('administracao_gui.messagebox.askyesno',return_value=True):
                for index,key in [(0,'conferir'),(1,'alterar'),(3,'restaurar'),(4,'conferir')]:
                    cb.current(index); root.update(); self.assertEqual(txt.get('1.0','end-1c'),plan[key]); copy.invoke(); root.update(); self.assertEqual(root.clipboard_get(),plan[key])
                cb.current(2); root.update(); self.assertTrue(copy.instate(['disabled']))
        finally: root.destroy()
