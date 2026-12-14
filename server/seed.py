from datetime import date, timedelta
from decimal import Decimal

from app import app
from config import db
from models import User, Expense


with app.app_context():

    # Creating a starter user
    user = User.query.filter_by(
        username="felix_user"
    ).first()

    if user is None:
        user = User(
            username="felix_user",
            email="felix@moringa.com"
        )
        user.password_hash = "FelixPass123"

        db.session.add(user)
        db.session.flush()

    # Create starter expenses if the user has none
    if not Expense.query.filter_by(user_id=user.id).first():

        expenses = [
            Expense(
                title="Office Supplies",
                description="Stationery and office materials",
                amount=Decimal("1200.00"),
                category="Office",
                expense_date=date.today(),
                user_id=user.id
            ),
            Expense(
                title="Transport",
                description="Transport for business errands",
                amount=Decimal("850.00"),
                category="Transport",
                expense_date=date.today() - timedelta(days=1),
                user_id=user.id
            ),
            Expense(
                title="Internet",
                description="Monthly internet subscription",
                amount=Decimal("2500.00"),
                category="Utilities",
                expense_date=date.today() - timedelta(days=2),
                user_id=user.id
            )
        ]

        db.session.add_all(expenses)

    db.session.commit()

    print("Database seeded successfully.")
