import unittest
from pathlib import Path
from catalogo import COMANDOS
from importador import carregar,join_sql
from geradores import merge,literal,coluna,q
class TestStudy(unittest.TestCase):
    def test_catalogo(self): self.assertGreaterEqual(len(COMANDOS),100)
    def test_importacao(self):
        base=Path(__file__).parent/'exemplos'; m=None
        for n in ('loja_informatica_sql.sql','loja_informatica_erd.erd','loja_informatica_diagrama.graphml'):m=merge(m,carregar(base/n,'loja_informatica'))
        self.assertEqual(len(m['tabelas']),4);self.assertEqual(sum(len(t['campos']) for t in m['tabelas'].values()),18);self.assertEqual(len(m['relacoes']),3)
        for r in m['relacoes']:self.assertIn('INNER JOIN',join_sql(m,r))
    def test_geradores(self):
        self.assertEqual(literal("O'Brien"),"'O''Brien'");self.assertEqual(literal('12.30','Número'),'12.30');self.assertEqual(coluna('id','INT',True,True,True),'`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY')
        with self.assertRaises(ValueError):q('a;b')
        with self.assertRaises(ValueError):literal('1 OR 1=1','Número')
if __name__=='__main__':unittest.main()
