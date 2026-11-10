# ProntoDesk

**Customer Support Ticket Web Application**

A simple web application developed for the **Business Programming for Business** module of the **Digital4Business Master's Programme**, NOVA IMS Portugal.

ProntoDesk allows customers to submit support requests and provides a centralised interface to manage and track tickets until resolution.

## Features

- Create support tickets with customer name, email, subject and description.
- View all submitted tickets.
- View individual ticket details.
- Edit existing tickets and update their status.
- Filter tickets by status: Open, In Progress and Resolved.
- Basic JavaScript form validation and character counter.
- SQLite database for persistent ticket storage.

## Technologies

- **Backend:** Python, Flask, Flask-SQLAlchemy
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Development:** Visual Studio Code, Git, GitHub

## Requirements

- Python 3.x
- Flask
- Flask-SQLAlchemy
- A modern web browser

## Installation and Execution

Clone the repository:

```bash
git clone https://github.com/trmeiamanen/ProntoDesk.git
cd ProntoDesk
```

Install the dependencies:

```bash
pip install flask flask-sqlalchemy
```

Start the application:

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

The SQLite database is stored locally and is excluded from Git version control.


**Submission deadline:** 21 December 2026

## License

Academic project developed for educational purposes.
