# ProntoDesk

**Customer Support Ticket Web Application**

A web application developed for the **Business Programming for Business** module of the **Digital4Business Master's Programme**, NOVA IMS Portugal.

ProntoDesk allows users to submit support requests and provides a centralised interface to manage, monitor and track tickets until resolution.

## Features

- Create support tickets with customer name, email, subject, description and priority (Low or High).
- View and edit existing tickets, including their status and priority.
- Manage ticket statuses: Open, In Progress and Resolved.
- Automatically record ticket creation and resolution timestamps.
- Filter tickets by resolution status (All, Unresolved, Resolved).
- Browse tickets with pagination (10 tickets per page).
- JavaScript email validation with a reusable error dialog and visual feedback.
- Description character counter with a 500-character limit.
- Light/Dark Mode with user preference saved in a browser cookie.
- Responsive interface with reusable navigation and CSS components.
- SQLite database with automatic initialisation and 75 sample tickets for testing.

## Technologies

- **Backend:** Python, Flask, Flask-SQLAlchemy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript, Jinja2
- **Development:** Visual Studio Code, Git, GitHub

## Requirements

- Python 3.x
- Flask
- Flask-SQLAlchemy
- A modern web browser

## Installation and Execution

**1. Clone the repository**

```bash
git clone https://github.com/trmeiamanen/ProntoDesk.git
cd ProntoDesk
```

**2. Install the dependencies**

```bash
pip install -r requirements.txt
```

**3. Start the application**

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

On first execution, the application automatically creates the SQLite database and populates it with 75 sample tickets if the `ticket` table does not exist.

### Database Reset

To manually reset the database and reload the sample tickets:

```bash
python init_db.py
```

Type `RESET` when prompted.

**Warning:** This deletes all existing tickets and recreates the table with the latest structure.

The SQLite database (`instance/tickets.db`) is stored locally and excluded from Git version control.

## Testing

To run unit tests:

```bash
python -m unittest discover -s tests -v
```

## Project Information

- **Programme:** Digital4Business Master's Programme
- **Institution:** NOVA IMS Portugal
- **Module:** Business Programming for Business
- **Project:** Option A – Customer Support Ticket Web App
- **Lecturer:** Américo Rio
- **Group:** 4
- **David Reilly** – 261019933
- **Leonie McLaughlin** – 262013081
- **Ruben Miguel** – 263042104
- **Submission deadline:** 21 December 2026


## License

Academic project developed for educational purposes.
