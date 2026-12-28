import unittest

from movement_service import create_movement, folio_exists, soft_delete_movement, update_movement


class FakeResponse:
    def __init__(self, data=None):
        self.data = data or []


class FakeQuery:
    def __init__(self, table_name, result_data=None):
        self.table_name = table_name
        self.result_data = result_data or []
        self.calls = []

    def select(self, value):
        self.calls.append(("select", value))
        return self

    def insert(self, value):
        self.calls.append(("insert", value))
        return self

    def update(self, value):
        self.calls.append(("update", value))
        return self

    def eq(self, column, value):
        self.calls.append(("eq", column, value))
        return self

    def limit(self, value):
        self.calls.append(("limit", value))
        return self

    def execute(self):
        self.calls.append(("execute",))
        return FakeResponse(self.result_data)


class FakeSupabase:
    def __init__(self, result_data=None):
        self.query = FakeQuery("movimientos", result_data)

    def table(self, name):
        if name != "movimientos":
            raise AssertionError(name)
        return self.query


class MovementServiceTests(unittest.TestCase):
    def test_folio_check_uses_existing_folio_column(self):
        db = FakeSupabase([{"Folio": "OC-1"}])
        self.assertTrue(folio_exists(db, "OC-1"))
        self.assertIn(("eq", "Folio", "OC-1"), db.query.calls)

    def test_create_and_update_keep_payloads(self):
        db = FakeSupabase()
        payload = {"Folio": "OC-2", "Activo": 1}
        create_movement(db, payload)
        update_movement(db, "OC-2", {"Estatus": "Recibido"})
        self.assertIn(("insert", payload), db.query.calls)
        self.assertIn(("eq", "Folio", "OC-2"), db.query.calls)
        self.assertIn(("update", {"Estatus": "Recibido"}), db.query.calls)

    def test_delete_is_soft_and_preserves_folio(self):
        db = FakeSupabase()
        soft_delete_movement(db, "OC-3")
        self.assertIn(("update", {"Activo": 0}), db.query.calls)
        self.assertIn(("eq", "Folio", "OC-3"), db.query.calls)


if __name__ == "__main__":
    unittest.main()
