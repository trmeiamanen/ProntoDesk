"""Reset ProntoDesk's SQLite database and load 75 test sample tickets.
Run from the ProntoDesk project root:
    python init_db.py
WARNING: DROPS the existing ticket table and DELETES all existing tickets.
Uses only the Python standard library (sqlite3).
"""

from datetime import datetime, timedelta
from pathlib import Path
import random
import sqlite3
import unicodedata

DB_PATH = Path(__file__).resolve().parent / "instance" / "tickets.db"
SEED = 20261114  # Repeatable sample data across developers

# The exact module titles follow the Digital4Business programme page.
MODULES = [
    "Business Programming",
    "AI for Business",
    "Blockchain Technologies",
    "Digital Transformation",
    "Cloud Computing for Business",
    "Cybersecurity", 
    "Internet of Things", 
    "Quantum Computing", 
    "Innovation",
    "Risk and Change Management",
    "Generative AI"
]

# 75 random European first names, without surnames.
NAMES = [
    "Sofia", "Lucas", "Emma", "Hugo", "Olivia", "Mateo", "Ines", "Luca",
    "Clara", "Noah", "Elena", "Milan", "Alice", "Leo", "Eva", "Oscar",
    "Isabel", "Felix", "Marta", "Niko", "Sara", "Emil", "Ana", "Theo",
    "Laura", "Adam", "Lena", "Marco", "Nina", "David", "Iris", "Pavel",
    "Amelia", "Tomas", "Julia", "Erik", "Beatriz", "Rafael", "Chloe", "Andrei",
    "Camila", "Matteo", "Freya", "Jonas", "Lucia", "Anton", "Greta", "Daniel",
    "Alicia", "Victor", "Daria", "Samuel", "Helena", "Filip", "Bianca", "Elias",
    "Petra", "Martin", "Celia", "Oskar", "Maja", "Tiago", "Leonie", "Bruno",
    "Louise", "Ivan", "Teresa", "Jan", "Carla", "Kasper", "Mia", "Adrian",
    "Rita", "Aleks", "Aria",
]

# One realistic issue per module/scenario combination = 5 x 15 = 75 tickets.
# Each description elaborates on the subject and names the affected module.
ISSUES = [
    ("Moodle module not visible", "I am enrolled, but the module does not appear on my Moodle dashboard. Could you check my access?"),
    ("Teams lecture link not working", "The link to the live lecture in Teams returns an error. Could you share the correct meeting link?"),
    ("Lecture recording unavailable", "I missed the last lecture, and its recording is not available in Moodle. Could you publish it?"),
    ("E-tivity still not graded", "My submitted e-tivity still shows no grade or feedback. Could you confirm when the assessment will be completed?"),
    ("Assignment upload fails", "Moodle displays an error when I upload my assignment file. I have tried again with a smaller file."),
    ("Submission deadline unclear", "The deadline shown in Moodle seems different from the date mentioned in class. Which date should we follow?"),
    ("Course slides missing", "The slides for the latest lecture are not available in the module resources section. Could you upload them?"),
    ("Teams meeting access denied", "I can see the lecture invitation, but Teams says I do not have permission to join the meeting."),
    ("Quiz attempt not recorded", "I completed the Moodle quiz, but the attempt is not visible in my results. Could you verify it?"),
    ("Incorrect assessment grade", "The grade displayed for my assignment does not match the feedback. Could you review the assessment entry?"),
    ("Forum discussion locked", "I cannot reply to the required Moodle discussion forum because it appears to be locked."),
    ("Practical exercise files missing", "The starter files referenced during the lecture cannot be found in Moodle. Could you add them?"),
    ("Reading materials inaccessible", "A required article link in Moodle returns an access-denied message. Is there an alternative link?"),
    ("Group project area unavailable", "My group cannot access the shared project submission area in Moodle. Could you check our permissions?"),
    ("Lecture timetable mismatch", "The Moodle calendar and Teams invitation show different lecture times. Could you confirm the correct schedule?"),
]


def email_for(name: str) -> str:
    """Produce an ASCII test email, e.g. 'ines_test@digital4business.eu'."""
    ascii_name = unicodedata.normalize("NFKD", name)
    ascii_name = "".join(c for c in ascii_name if not unicodedata.combining(c))
    return f"{ascii_name.lower()}_test@digital4business.eu"


def generate_tickets():
    rng = random.Random(SEED)
    names = NAMES.copy()
    rng.shuffle(names)

    # 30 Open, 25 In Progress, 20 Resolved, in mixed order.
    statuses = ["Open"] * 30 + ["In Progress"] * 25 + ["Resolved"] * 20
    rng.shuffle(statuses)

    # Random 2026 dates within the current semester, never in the future.
    semester_start = datetime(2026, 9, 7, 8, 0)
    latest_creation = datetime(2026, 11, 12, 18, 0)
    upper_resolution = datetime(2026, 11, 14, 18, 0)
    creation_minutes = int((latest_creation - semester_start).total_seconds() // 60)

    tickets = []
    for index in range(75):
        module = MODULES[index % len(MODULES)]
        issue_title, issue_description = ISSUES[index % len(ISSUES)]
        name = names[index]
        created = semester_start + timedelta(minutes=rng.randint(0, creation_minutes))
        status = statuses[index]
        priority = rng.choices(["Low", "High"], weights=[3, 1], k=1)[0]

        resolved_at = None
        if status == "Resolved":
            # Resolution always follows creation and stays within November 2026.
            earliest_resolved = created + timedelta(hours=2)
            max_minutes = int((upper_resolution - earliest_resolved).total_seconds() // 60)
            resolved = earliest_resolved + timedelta(minutes=rng.randint(0, max_minutes))
            resolved_at = resolved.strftime("%Y-%m-%d %H:%M:%S")

        tickets.append((
            name,
            email_for(name),
            f"{module}: {issue_title}",
            f"Regarding {module}: {issue_description}",
            status,
            priority,
            created.strftime("%Y-%m-%d %H:%M:%S"),
            resolved_at,
        ))

    return tickets


def create_and_populate(conn):
    """Create the ticket table and insert 75 sample tickets."""

    conn.execute("""
        CREATE TABLE ticket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(254) NOT NULL,
            subject VARCHAR(255) NOT NULL,
            description TEXT NOT NULL,
            description_history TEXT NOT NULL DEFAULT '[]',
            status VARCHAR(20) NOT NULL DEFAULT 'Open'
                CHECK (status IN ('Open', 'In Progress', 'Resolved')),
            priority VARCHAR(10) NOT NULL DEFAULT 'Low'
                CHECK (priority IN ('Low', 'High')),
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            resolved_at DATETIME,
            CHECK (resolved_at IS NULL OR resolved_at >= created_at)
        )
    """)

    conn.executemany("""
        INSERT INTO ticket
            (name, email, subject, description, status,
             priority, created_at, resolved_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, generate_tickets())

    print("Ticket table created with 75 sample tickets.")


def initialize_if_missing():
    """Initialize the database only when the ticket table is missing."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        exists = conn.execute("""
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name = 'ticket'
        """).fetchone()

        if exists:
            columns = {
                row[1] for row in conn.execute("PRAGMA table_info(ticket)")
            }
            if "description_history" not in columns:
                conn.execute("""
                    ALTER TABLE ticket
                    ADD COLUMN description_history TEXT NOT NULL DEFAULT '[]'
                """)
                print("Added description history column.")
            print("Ticket table already exists.")
            return

        create_and_populate(conn)


def main():
    """Manually reset the database and reload sample tickets."""

    print(f"WARNING: This will DELETE all existing tickets in {DB_PATH}")
    confirmation = input("Type RESET to continue: ").strip()

    if confirmation != "RESET":
        print("Cancelled. The database was not modified.")
        return

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS ticket")
        create_and_populate(conn)

    print("Database reset completed successfully.")


if __name__ == "__main__":
    main()
