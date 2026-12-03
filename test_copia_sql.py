import unittest
from unittest.mock import Mock, patch
from mysql_study import App
from administracao_gui import Painel

class TestCopiaSQL(unittest.TestCase):
    @patch('mysql_study.messagebox.showinfo')
    def test_relatorio_nao_copia_nem_exporta(self, info):
        app=App.__new__(App); app.root=Mock(); txt=Mock(); txt.report_only=True
        App.copiar(app,txt); App.exportar(app,txt)
        txt.get.assert_not_called(); app.root.clipboard_append.assert_not_called()
        self.assertEqual(info.call_count,2)

    def test_sql_individual(self):
        app=App.__new__(App); app.root=Mock(); app.status=Mock(); txt=Mock(); txt.report_only=False
        txt.get.return_value='SHOW CREATE TABLE `lab`.`vendas`;'
        with patch('mysql_study.messagebox.askyesno',return_value=True): App.copiar(app,txt)
        app.root.clipboard_append.assert_called_once_with(txt.get.return_value)

    @patch('administracao_gui.simpledialog.askstring',side_effect=['7','4','senha ficticia'])
    @patch('administracao_gui.ids_main')
    def test_plano_separado(self, main, dialog):
        p=Painel.__new__(Painel); p.target=Mock(return_value=('lab','clientes')); p.connected_user='root'; p.connected_port=3306; p.p=Mock(); p.app=Mock(); p.out=Mock(); p.plan_window=Mock()
        plan={'conferir':'SHOW CREATE TABLE `lab`.`vendas`;','alterar':'ALTER TABLE exemplo;', 'restaurar':'ALTER TABLE exemplo2;'}
        def fake(*args,**kwargs):
            kwargs['plano'](plan); print('BLOQUEADO: relatório')
        main.side_effect=fake; p.maint(); p.plan_window.assert_called_once_with(plan)
        self.assertIn('BLOQUEADO',p.app.show.call_args.args[1]); self.assertEqual(main.call_count,1)
