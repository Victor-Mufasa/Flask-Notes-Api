import random

from faker import Faker

from app import app
from config import db
from models import User, Note

fake = Faker()

NUM_USERS = 5
NOTES_PER_USER = (3, 8)
CATEGORIES = ["general", "work", "personal", "ideas", "todo"]


with app.app_context():
    print("Clearing old data...")
    Note.query.delete()
    User.query.delete()
    db.session.commit()

    print("Creating demo user...")
    demo = User(username="demo")
    demo.set_password("password123")
    db.session.add(demo)
    db.session.commit()

    print(f"Creating {NUM_USERS} fake users...")
    users = [demo]
    used = {"demo"}

    for _ in range(NUM_USERS):
        username = fake.user_name()[:30]
        while username in used:
            username = fake.user_name()[:30]
        used.add(username)

        u = User(username=username)
        u.set_password("password123")
        db.session.add(u)
        users.append(u)

    db.session.commit()

    print("Creating fake notes...")
    notes = []
    for user in users:
        count = random.randint(*NOTES_PER_USER)
        for _ in range(count):
            notes.append(
                Note(
                    title=fake.sentence(nb_words=5)[:120],
                    content=fake.paragraph(nb_sentences=4),
                    category=random.choice(CATEGORIES),
                    user_id=user.id,
                )
            )

    db.session.add_all(notes)
    db.session.commit()

    print(f"Seeded {User.query.count()} users and {Note.query.count()} notes.")