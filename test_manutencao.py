import unittest
from pathlib import Path
from importador import carregar
from manutencao import ids, pk_importada, proteger_update, preflight, troca_fk
class TestManutencao(unittest.TestCase):
    def setUp(self): self.m=carregar(Path(__file__).parent/'exemplos/loja_informatica_sql.sql')
    def test_pk(self): self.assertEqual(pk_importada(self.m,'loja_informatica','clientes'),['id_cliente'])
    def test_update(self):
        proteger_update(self.m,'loja_informatica','clientes',[('`nome`',"'Teste'")])
        with self.assertRaises(ValueError): proteger_update(self.m,'loja_informatica','clientes',[('`id_cliente`','4')])
        with self.assertRaises(ValueError): proteger_update(None,'loja_informatica','clientes',[('`nome`','4')])
    def test_ids(self):
        self.assertEqual(ids('7','4','int'),(7,4))
        for a,b in [('7','7'),('7','0'),('7','2147483648'),('1;DROP','4')]:
            with self.assertRaises(ValueError):ids(a,b,'int')
    def test_preflight(self):
        s=preflight('loja_informatica','clientes','id_cliente','7','4'); self.assertIn('IN (7, 4)',s);self.assertIn('REFERENCED_TABLE_SCHEMA',s);self.assertNotIn('UPDATE `',s)
    def test_troca(self):
        r=dict(TABLE_SCHEMA='loja_informatica',TABLE_NAME='vendas',COLUMN_NAME='id_cliente',CONSTRAINT_NAME='fk_vendas_clientes',REFERENCED_TABLE_SCHEMA='loja_informatica',REFERENCED_TABLE_NAME='clientes',REFERENCED_COLUMN_NAME='id_cliente',DELETE_RULE='RESTRICT',UPDATE_RULE='RESTRICT',MATCH_OPTION='NONE')
        self.assertIn('ON DELETE RESTRICT ON UPDATE CASCADE',troca_fk(r,'fk_temp'))
        self.assertIn('DROP FOREIGN KEY `fk_temp`',troca_fk(r,'fk_temp',True)); self.assertTrue(troca_fk(r,'fk_temp',True).endswith('ON UPDATE RESTRICT;'))
