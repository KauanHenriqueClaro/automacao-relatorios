import tempfile
import unittest
from pathlib import Path
from main import caminho_relatorio, pdf_valido, limpar_nome


class TestRelatorios(unittest.TestCase):
    def test_disciplinas_diferentes(self):
        base = dict(turma='Turma A', bimestre=1, ano=2026, id='101')
        a = caminho_relatorio(Path('pdfs'), dict(base, disciplina='Língua Portuguesa'))
        b = caminho_relatorio(Path('pdfs'), dict(base, disciplina='Matemática'))
        self.assertNotEqual(a, b)
        self.assertIn('Matemática', b.name)
        self.assertEqual(b.parent, Path('pdfs/2026/Turma A'))

    def test_nome_seguro(self):
        self.assertEqual(limpar_nome('..'), 'sem-nome')
        self.assertEqual(limpar_nome('A/B:C'), 'A-B-C')

    def test_pdf_invalido(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / 'a.pdf'
            arquivo.write_bytes(b'')
            self.assertFalse(pdf_valido(arquivo))
            arquivo.write_bytes(b'%PDF-1.7\n')
            self.assertTrue(pdf_valido(arquivo))


if __name__ == '__main__':
    unittest.main()
