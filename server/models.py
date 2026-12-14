from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy import CheckConstraint
from sqlalchemy.orm import validates

from config import db, bcrypt


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    _password_hash = db.Column(db.String, nullable=False)

    # One user can have many expenses
    expenses = db.relationship(
        "Expense",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    @hybrid_property
    def password_hash(self):
        raise AttributeError("Password hash cannot be accessed.")

    @password_hash.setter
    def password_hash(self, password):
        self._password_hash = bcrypt.generate_password_hash(
            password.encode("utf-8")
        ).decode("utf-8")

    def authenticate(self, password):
        return bcrypt.check_password_hash(
            self._password_hash,
            password.encode("utf-8")
        )

    def __repr__(self):
        return f"User {self.username}, ID {self.id}"

    @validates("username", "email")
    def validate_required_fields(self, key, value):
        if not value or not value.strip():
            raise ValueError(f"{key.capitalize()} cannot be empty.")
        return value.strip()


class Expense(db.Model):
    __tablename__ = "expenses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    expense_date = db.Column(db.Date, nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # Each expense belongs to one user
    user = db.relationship("User", back_populates="expenses")

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="check_expense_amount_positive"
        ),
    )

    @validates("title", "category")
    def validate_required_fields(self, key, value):
        if not value or not value.strip():
            raise ValueError(f"{key.capitalize()} cannot be empty.")
        return value.strip()

    def __repr__(self):
        return f"Expense {self.title}, Amount {self.amount}, ID {self.id}"