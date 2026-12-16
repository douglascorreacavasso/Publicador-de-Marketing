import unittest
import tempfile
import sqlite3
from contextlib import closing
from pathlib import Path
from app.motor import processar
from app.__main__ import registrar, EXEMPLO
class TestMotor(unittest.TestCase):
    def test_validacao(self):
        self.assertEqual(processar(EXEMPLO)["chave_preliminar"],processar(EXEMPLO)["chave_preliminar"])
        self.assertEqual(processar(EXEMPLO)["estado"],"pre_validado")
        with self.assertRaises(ValueError):processar(EXEMPLO.replace("true","false"))
    def test_historico(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"dados.sqlite";registrar(p,EXEMPLO,processar(EXEMPLO))
            with closing(sqlite3.connect(p)) as c:self.assertEqual(c.execute("SELECT count(*) FROM execucoes").fetchone()[0],1)
