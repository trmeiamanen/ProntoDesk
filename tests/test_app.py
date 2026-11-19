import json
import unittest

from app import app, db, Ticket
from datetime import datetime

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

        response = self.client.post("/new",
            data={
            "name": "Test Customer",
            "email": "customer@example.com",
            "subject": "Login issue",
            "description": "I cannot log in.",
            "priority": "High",
            },
    
        )
        ticket = Ticket.query.filter_by(subject="Login issue").first()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.status, "Open")

    def test_ticket_redirection_after_submission(self):
        response = self.client.post("/new",
            data={
                "name": "Test Customer",
                "email": "customer@example.com",
                "subject": "Login issue",
                "description": "I cannot log in.",
                "priority": "High",
            },
        )

        self.assertEqual(self.client.get("/tickets").status_code, 200)
        
    def test_ticket_not_created_when_description_is_missing(self):
        subject = "Incomplete ticket"

        response = self.client.post("/new",
            data={
                "name": "Test Customer",
                "email": "customer@example.com",
                "subject": subject,
                #"description" is missing,
                "status": "Resolved",
                "priority": "High",
            },
        )

        assert response.status_code == 400
        assert Ticket.query.filter_by(subject=subject).first() is None

    def test_resolved_filter_shows_only_resolved_tickets(self):
        self.add_ticket("Resolved ticket", status="Resolved")
        self.add_ticket("Open ticket", status="Open")

        response = self.client.get("/tickets?show=resolved")
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Resolved ticket", body)
        self.assertNotIn("Open ticket", body)

    def test_unresolved_filter_shows_open_and_in_progress_tickets(self):
        self.add_ticket("Open ticket")
        self.add_ticket("In progress ticket", status="In Progress")
        self.add_ticket("Resolved ticket", status="Resolved")

        response = self.client.get("/tickets?show=unresolved")
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Open ticket", body)
        self.assertIn("In progress ticket", body)
        self.assertNotIn("Resolved ticket", body)

    def test_search_filters_tickets_by_subject_keyword(self):
        self.add_ticket("Cannot reset password")
        self.add_ticket("Invoice question")

        response = self.client.get("/tickets?search=PASSWORD")
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Cannot reset password", body)
        self.assertNotIn("Invoice question", body)

    def test_missing_ticket_returns_404(self):
        response = self.client.get("/ticket/999999")

        self.assertEqual(response.status_code, 404)

    def test_edit_ticket_updates_details_and_status(self):
        ticket = self.add_ticket("Original subject")

        response = self.client.post(
            f"/ticket/{ticket.id}/edit",
            data={
                "name": ticket.name,
                "email": ticket.email,
                "subject": ticket.subject,
                "description": "Updated description.",
                "status": "Resolved",
                "priority": "High",
            },
        )

        self.assertEqual(response.status_code, 302)

        updated_ticket = db.session.get(Ticket, ticket.id)
        self.assertEqual(updated_ticket.description, "Updated description.")
        self.assertEqual(updated_ticket.status, "Resolved")

    def test_description_change_is_saved_and_shown_as_update(self):
        original_description = "I cannot accesss moodle."
        updated_description = "You should now have access to moodle."
        ticket = self.add_ticket("Description history test")
        ticket.description = original_description
        db.session.flush()

        response = self.client.post(
            f"/ticket/{ticket.id}/edit",
            data={
                "name": ticket.name,
                "email": ticket.email,
                "subject": ticket.subject,
                "description": updated_description,
                "status": ticket.status,
                "priority": ticket.priority,
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertLess(body.index("<h2>Query</h2>"), body.index(original_description))
        self.assertLess(
            body.index(original_description),
            body.index("<h2>Updates</h2>")
        )
        self.assertLess(
            body.index("<h2>Updates</h2>"),
            body.index(updated_description)
        )

        history = json.loads(ticket.description_history)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["description"], original_description)
        self.assertIn("changed_at", history[0])

    def test_edit_ticket_presents_form_with_current_details(self):
        ticket = self.add_ticket("Edit Test Ticket")
    
        response = self.client.get(f"/ticket/{ticket.id}/edit")
        body = response.get_data(as_text=True)
        assert f'value="{ticket.name}"' in body
        assert f'value="{ticket.email}"' in body
        assert f'value="{ticket.subject}"' in body
        assert f'>{ticket.description}<' in body
        assert f'selected>{ticket.status}<' in body

    def test_resolving_ticket_sets_resolved_at(self):
        ticket = self.add_ticket("Ticket to resolve")

        response = self.client.post(
        f"/ticket/{ticket.id}/edit",
        data={
            "name": ticket.name,
            "email": ticket.email,
            "subject": ticket.subject,
            "description": ticket.description,
            "status": "Resolved",
            "priority": ticket.priority,
        },
    )

        self.assertEqual(response.status_code, 302)

        updated_ticket = db.session.get(Ticket, ticket.id)
        self.assertEqual(updated_ticket.status, "Resolved")
        self.assertIsNotNone(updated_ticket.resolved_at)

    def test_ticket_detail_page_shows_ticket(self):
        ticket = self.add_ticket("Detail page test")

        response = self.client.get(f"/ticket/{ticket.id}")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Detail page test", response.get_data(as_text=True))

    def test_ticket_list_pagination_sorts_newest_first(self):
        for number in range(1, 12):
            ticket = self.add_ticket(f"Pagination ticket {number}")
            ticket.created_at = datetime(2026, 1, number)

        first_page = self.client.get("/tickets?page=1")
        first_page_body = first_page.get_data(as_text=True)
        second_page = self.client.get("/tickets?page=2")
        second_page_body = second_page.get_data(as_text=True)

        self.assertEqual(first_page.status_code, 200)
        self.assertIn("Pagination ticket 11", first_page_body)
        self.assertNotIn(">Pagination ticket 1</a>", first_page_body)
        self.assertEqual(second_page.status_code, 200)
        self.assertIn(">Pagination ticket 1</a>", second_page_body)
        self.assertNotIn("Pagination ticket 11", second_page_body)

    def test_editing_resolved_ticket_clears_resolved_at_and_updates_status(self):
        ticket = self.add_ticket("Reopen test", status="Resolved")
        ticket.resolved_at = datetime.now()
        db.session.flush()
        self.assertIsNotNone(ticket.resolved_at)

        response = self.client.post(
            f"/ticket/{ticket.id}/edit",
            data={
            "name": ticket.name,
            "email": ticket.email,
            "subject": ticket.subject,
            "description": ticket.description,
            "status": "Open",
            "priority": ticket.priority,
            },
        )
    
        self.assertEqual(response.status_code, 302)
        updated_ticket = db.session.get(Ticket, ticket.id)
        self.assertIsNone(updated_ticket.resolved_at)
        self.assertEqual(updated_ticket.status, "Open")
    


if __name__ == "__main__":
    unittest.main()