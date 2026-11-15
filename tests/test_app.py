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

    def add_ticket(self, subject, status="Open"):
        ticket = Ticket(
            name="Test Customer",
            email="customer@example.com",
            subject=subject,
            description="A test description.",
            status=status,
            priority="Low",
        )
        db.session.add(ticket)
        db.session.flush()
        return ticket

    def test_new_ticket_page_loads(self):
        response = self.client.get("/new")

        self.assertEqual(response.status_code, 200)

    def test_submitting_ticket(self):
        self.assertEqual(Ticket.query.count(), 0)
        self.add_ticket("Login issue")
        ticket = Ticket.query.filter_by(subject="Login issue").first()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.status, "Open")

if __name__ == "__main__":
    unittest.main()