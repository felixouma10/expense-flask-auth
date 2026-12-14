import os

from dotenv import load_dotenv
from flask import Flask, request, session, jsonify
from flask_migrate import Migrate
from flask_restful import Api, Resource
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from config import db, bcrypt
from models import User, Expense
from schemas import UserSchema, ExpenseSchema

# Load environment variables from .env
load_dotenv()

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expense_tracker.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Load the secret key from the environment
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing. Add it to server/.env.")

db.init_app(app)
bcrypt.init_app(app)

migrate = Migrate(app, db)

api = Api(app)


# Authentication middleware
@app.before_request
def check_if_logged_in():

    # Allow public endpoints
    if request.endpoint in ("home", "signup", "login"):
        return

    # Require authentication for protected endpoints
    if not session.get("user_id"):
        return jsonify({"error": "Unauthorized"}), 401


# Resources
class Home(Resource):

    def get(self):
        return {"message": "Expense Tracker Application"}, 200


class Signup(Resource):

    def post(self):

        data = request.get_json(silent=True) or {}

        try:
            user_data = UserSchema().load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 400

        existing_user = User.query.filter(
            (User.username == user_data["username"]) |
            (User.email == user_data["email"])
        ).first()

        if existing_user:
            return {
                "error": "Username or email already exists."
            }, 409

        user = User(
            username=user_data["username"],
            email=user_data["email"]
        )

        user.password_hash = user_data["password"]

        db.session.add(user)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {
                "error": "Username or email already exists."
            }, 409

        return UserSchema().dump(user), 201


class Login(Resource):

    def post(self):

        data = request.get_json(silent=True) or {}

        username = data.get("username")
        password = data.get("password")

        if (
            not isinstance(username, str)
            or not username.strip()
            or not isinstance(password, str)
            or not password
        ):
            return {
                "error": "Username and password are required."
            }, 400

        user = User.query.filter_by(
            username=username.strip()
        ).first()

        if user and user.authenticate(password):

            session.clear()
            session["user_id"] = user.id

            return {
                "message": "Login successful.",
                "user": UserSchema().dump(user)
            }, 200

        return {
            "error": "Invalid username or password."
        }, 401


class Logout(Resource):

    def delete(self):

        session.clear()

        return {
            "message": "Successfully logged out."
        }, 200


class Me(Resource):

    def get(self):

        user_id = session.get("user_id")

        user = User.query.filter_by(id=user_id).first()

        if user is None:
            session.clear()
            return {"error": "User not found."}, 404

        return UserSchema().dump(user), 200


# Expense Resources

class ExpenseList(Resource):

    def get(self):
        user_id = session["user_id"]

        # Read pagination values from the URL
        try:
            page = int(request.args.get("page", 1))
            per_page = int(request.args.get("per_page", 10))
        except ValueError:
            return {"error": "Page and per_page must be integers."}, 400

        if page < 1 or per_page < 1:
            return {"error": "Page and per_page must be positive."}, 400

        # Limit the maximum number of records per page
        per_page = min(per_page, 100)

        expenses = Expense.query.filter_by(
            user_id=user_id
        ).order_by(
            Expense.expense_date.desc(),
            Expense.id.desc()
        ).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )

        return {
            "expenses": ExpenseSchema(many=True).dump(expenses.items),
            "pagination": {
                "page": expenses.page,
                "per_page": expenses.per_page,
                "total_pages": expenses.pages,
                "total_expenses": expenses.total,
                "has_next": expenses.has_next,
                "has_previous": expenses.has_prev
            }
        }, 200

    def post(self):
        data = request.get_json(silent=True) or {}

        try:
            expense_data = ExpenseSchema().load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 400

        # Assign ownership using the logged-in user's session
        expense = Expense(
            **expense_data,
            user_id=session["user_id"]
        )

        db.session.add(expense)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"error": "Could not create expense."}, 400

        return ExpenseSchema().dump(expense), 201


class ExpenseByID(Resource):

    def get(self, expense_id):
        # Only retrieve expenses belonging to the logged-in user
        expense = Expense.query.filter_by(
            id=expense_id,
            user_id=session["user_id"]
        ).first()

        if expense is None:
            return {"error": "Expense not found."}, 404

        return ExpenseSchema().dump(expense), 200

    def patch(self, expense_id):
        expense = Expense.query.filter_by(
            id=expense_id,
            user_id=session["user_id"]
        ).first()

        if expense is None:
            return {"error": "Expense not found."}, 404

        data = request.get_json(silent=True) or {}

        if not data:
            return {"error": "Provide at least one field to update."}, 400

        try:
            expense_data = ExpenseSchema().load(
                data,
                partial=True
            )
        except ValidationError as err:
            return {"errors": err.messages}, 400

        for key, value in expense_data.items():
            setattr(expense, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return {"error": "Could not update expense."}, 400

        return ExpenseSchema().dump(expense), 200

    def delete(self, expense_id):
        expense = Expense.query.filter_by(
            id=expense_id,
            user_id=session["user_id"]
        ).first()

        if expense is None:
            return {"error": "Expense not found."}, 404

        db.session.delete(expense)
        db.session.commit()

        return {"message": "Expense deleted successfully."}, 200

# Register resources
api.add_resource(Home, "/", "/home", endpoint="home")
api.add_resource(Signup, "/signup", endpoint="signup")
api.add_resource(Login, "/login", endpoint="login")
api.add_resource(Logout, "/logout", endpoint="logout")
api.add_resource(Me, "/me", endpoint="me")
api.add_resource(ExpenseList, "/expenses", endpoint="expenses")
api.add_resource(ExpenseByID, "/expenses/<int:expense_id>", endpoint="expense")

if __name__ == "__main__":
    app.run(debug=True, port=5555)