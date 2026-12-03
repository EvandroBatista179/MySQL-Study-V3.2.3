import unittest
from unittest.mock import Mock, patch
from administracao_gui import Painel

class TestManutencaoGUI(unittest.TestCase):
    def setUp(self):
        self.panel = Painel.__new__(Painel)
        self.panel.target = Mock(return_value=('lab', 'clientes'))
        self.panel.connected_user = 'root'
        self.panel.connected_port = 3306
        self.panel.p = Mock()
        self.panel.app = Mock()
        self.panel.out = Mock()
        self.panel.app.show.side_effect = lambda widget, text: setattr(widget.get, 'return_value', text)

    @patch('administracao_gui.messagebox.askyesno', return_value=False)
    @patch('administracao_gui.simpledialog.askstring', side_effect=['7','4','senha ficticia'])
    @patch('administracao_gui.ids_main')
    def test_diagnostico(self, main, dialog, confirm):
        main.side_effect = lambda *a, **kw: print('Simulação concluída; nenhuma alteração.')
        self.panel.maint()
        self.assertIn('Simulação concluída', self.panel.app.show.call_args.args[1])
        self.assertEqual(main.call_count, 1)
        confirm.assert_called_once()

    @patch('administracao_gui.messagebox.askyesno')
    @patch('administracao_gui.simpledialog.askstring', side_effect=['7','4','senha ficticia'])
    @patch('administracao_gui.ids_main')
    def test_bloqueio(self, main, dialog, confirm):
        main.side_effect = lambda *a, **kw: print('BLOQUEADO: FK RESTRICT')
        self.panel.maint()
        self.assertIn('BLOQUEADO', self.panel.app.show.call_args.args[1])
        confirm.assert_not_called()

    @patch('administracao_gui.messagebox.askyesno', return_value=True)
    @patch('administracao_gui.simpledialog.askstring', side_effect=['7','4','senha ficticia'])
    @patch('administracao_gui.ids_main')
    def test_fluxo_autorizado_simulado(self, main, dialog, confirm):
        def fake(args, **kw):
            print('COMMIT simulado' if '--executar' in args else 'Simulação concluída; nenhuma alteração.')
        main.side_effect = fake
        self.panel.maint()
        self.assertEqual(main.call_count, 2)
        self.assertIn('--executar', main.call_args.args[0])
        self.assertIn('COMMIT simulado', self.panel.app.show.call_args.args[1])

if __name__ == '__main__':
    unittest.main()
