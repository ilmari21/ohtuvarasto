import re
import unittest

from web import create_app


class TestWarehouseWebApp(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def post_form(self, path, data):
        page = self.client.get("/")
        token = re.search(rb'name="csrf_token" value="([^"]+)"', page.data).group(1)
        return self.client.post(path, data={**data, "csrf_token": token})

    def test_lists_created_warehouses_and_balances(self):
        self.post_form("/warehouses", {"name": "Cold storage", "capacity": "20"})
        self.post_form("/warehouses", {"name": "Dry goods", "capacity": "50"})

        response = self.client.get("/")

        self.assertIn(b"Cold storage", response.data)
        self.assertIn(b"Dry goods", response.data)
        self.assertIn(b"Balance: 0</p>", response.data)
        self.assertIn(b"Capacity: 50.0", response.data)

    def test_add_and_remove_items_from_a_warehouse(self):
        self.post_form("/warehouses", {"name": "Cold storage", "capacity": "10"})

        self.post_form("/warehouses/1/add", {"quantity": "8"})
        response = self.client.get("/")
        self.assertIn(b"Balance: 8.0", response.data)

        self.post_form("/warehouses/1/remove", {"quantity": "3"})
        response = self.client.get("/")
        self.assertIn(b"Balance: 5.0", response.data)

    def test_inventory_operations_respect_capacity_and_available_balance(self):
        self.post_form("/warehouses", {"name": "Storage", "capacity": "10"})

        self.post_form("/warehouses/1/add", {"quantity": "15"})
        response = self.client.get("/")
        self.assertIn(b"Balance: 0</p>", response.data)
        self.assertIn(b"Not enough space in Storage", response.data)

        self.post_form("/warehouses/1/add", {"quantity": "8"})
        self.client.get("/")

        self.post_form("/warehouses/1/remove", {"quantity": "15"})
        response = self.client.get("/")
        self.assertIn(b"Balance: 8.0", response.data)
        self.assertIn(b"Not enough items in Storage", response.data)

    def test_rejects_invalid_warehouse_and_inventory_values(self):
        self.post_form("/warehouses", {"name": "Invalid", "capacity": "0"})
        self.assertIn(b"No warehouses have been created.", self.client.get("/").data)

        self.post_form("/warehouses", {"name": "Storage", "capacity": "10"})
        self.post_form("/warehouses/1/add", {"quantity": "-2"})
        response = self.client.get("/")
        self.assertIn(b"Balance: 0</p>", response.data)

    def test_unknown_warehouse_returns_not_found(self):
        response = self.post_form("/warehouses/99/add", {"quantity": "1"})

        self.assertEqual(response.status_code, 404)

    def test_rejects_posts_without_a_csrf_token(self):
        response = self.client.post(
            "/warehouses", data={"name": "Storage", "capacity": "10"}
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
