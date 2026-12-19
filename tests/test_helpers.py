import ast, types, unittest
from datetime import date
from pathlib import Path
# Extract pure helpers from app.py without importing streamlit/pandas/plotly.
src = (Path(__file__).resolve().parent.parent / "app.py").read_text(encoding="utf-8")
tree = ast.parse(src)
wanted = {"money", "classify", "fmt_date"}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
pd = types.SimpleNamespace(notna=lambda v: v is not None)
ns = {"pd": pd}
exec(compile(ast.Module(body=nodes, type_ignores=[]), "app.py", "exec"), ns)

class HelpersTest(unittest.TestCase):
    def test_money_pt_br(self):
        self.assertEqual(ns["money"](1234.5), "R$ 1.234,50")
        self.assertEqual(ns["money"](0), "R$ 0,00")
    def test_classify_known_categories(self):
        self.assertEqual(ns["classify"]("Aluguel de dezembro"), "Moradia")
        self.assertEqual(ns["classify"]("iFood pedido"), "Delivery")
        self.assertEqual(ns["classify"]("Salário mensal"), "Renda")
    def test_classify_fallback(self):
        self.assertEqual(ns["classify"]("coisa qualquer"), "Outros")
        self.assertEqual(ns["classify"]("coisa", "Manual"), "Manual")
    def test_fmt_date(self):
        self.assertEqual(ns["fmt_date"](date(2026, 12, 19)), "19/12/2026")

if __name__ == "__main__": unittest.main()
