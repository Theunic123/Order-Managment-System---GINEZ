import unittest
import ast
from pathlib import Path

from navigation import navigation_pages, page_needs_movements


class NavigationTests(unittest.TestCase):
    def test_operations_is_the_default_screen(self):
        self.assertEqual("Operaciones", navigation_pages(False)[0])

    def test_admin_screen_is_only_offered_to_admin(self):
        self.assertNotIn("Panel Admin", navigation_pages(False))
        self.assertIn("Panel Admin", navigation_pages(True))

    def test_movement_table_is_loaded_only_for_operations_and_calendar(self):
        self.assertTrue(page_needs_movements("Operaciones"))
        self.assertTrue(page_needs_movements("Calendario"))
        for page in ("Dashboard", "Planeación", "Torre CEDIS", "ETL", "MDM"):
            with self.subTest(page=page):
                self.assertFalse(page_needs_movements(page))

    def test_heavy_page_modules_are_not_imported_at_module_start(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        tree = ast.parse(app_path.read_text(encoding="utf-8-sig"))
        eager_imports = set()
        for node in tree.body:
            if isinstance(node, ast.Import):
                eager_imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                eager_imports.add(node.module.split(".")[0])
        self.assertTrue({"mrp_engine", "etl_engine", "ventas_etl", "plotly"}.isdisjoint(eager_imports))
        self.assertIn("page_needs_movements", app_path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
