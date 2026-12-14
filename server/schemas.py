from decimal import Decimal

from marshmallow import Schema, fields, validate


# User Schema
class UserSchema(Schema):
    id = fields.Integer(dump_only=True)

    username = fields.String(
        required=True,
        validate=validate.Regexp(
            r".*\S.*",
            error="Username cannot be empty."
        )
    )

    email = fields.Email(required=True)

    # Password is accepted during signup but never returned
    password = fields.String(
        required=True,
        load_only=True,
        validate=validate.Length(min=8)
    )


# Expense Schema
class ExpenseSchema(Schema):
    id = fields.Integer(dump_only=True)

    title = fields.String(
        required=True,
        validate=validate.Regexp(
            r".*\S.*",
            error="Title cannot be empty."
        )
    )

    description = fields.String(
        allow_none=True,
        load_default=None
    )

    amount = fields.Decimal(
        required=True,
        as_string=True,
        places=2,
        validate=validate.Range(
            min=Decimal("0.01"),
            error="Amount must be greater than zero."
        )
    )

    category = fields.String(
        required=True,
        validate=validate.Regexp(
            r".*\S.*",
            error="Category cannot be empty."
        )
    )

    expense_date = fields.Date(required=True)

    # Assigned from the authenticated user's session
    user_id = fields.Integer(dump_only=True)