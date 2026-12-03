import unittest
from editor_registros import Banco, converter
class TestEditor(unittest.TestCase):
    def setUp(self):
        self.b=Banco(None); self.c={'DATA_TYPE':'varchar','IS_NULLABLE':'YES','EXTRA':'','GENERATION_EXPRESSION':''}; self.b.estrutura=lambda b,t:({'ENGINE':'InnoDB','TABLE_TYPE':'BASE TABLE'},{'id':dict(self.c,DATA_TYPE='int'),'nome':self.c},['id'])
    def test_update(self):
        sql,p=self.b.preparar('lab','t','UPDATE',{'nome':"O'Brien"},{'id':1}); self.assertEqual(p,("O'Brien",1));self.assertNotIn("O'Brien",sql)
    def test_pk(self):
        with self.assertRaises(ValueError):self.b.preparar('lab','t','UPDATE',{'id':2},{'id':1})
    def test_key(self):
        with self.assertRaises(ValueError):self.b.preparar('lab','t','DELETE',{}, {})
    def test_types(self):
        self.assertEqual(converter('12',dict(self.c,DATA_TYPE='int')),12)
        with self.assertRaises(ValueError):converter('NaN',dict(self.c,DATA_TYPE='decimal'))
    def test_composite(self):
        self.b.estrutura=lambda b,t:({'ENGINE':'InnoDB','TABLE_TYPE':'BASE TABLE'},{'a':self.c,'b':self.c,'nome':self.c},['a','b'])
        s,p=self.b.preparar('lab','t','UPDATE',{'nome':'x'},{'b':2,'a':1});self.assertEqual(p,('x',1,2));self.assertIn('`a`=%s AND `b`=%s',s)
