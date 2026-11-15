import unittest

from app import app, db, Ticket

class ProntoDeskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Configure the app to use a temporary in-memory database.
        app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            SECRET_KEY="test-secret",
        )

    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()
        db.create_all()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_page_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)



if __name__ == "__main__":
    unittest.main()