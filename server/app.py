from flask import Flask, request, session
from flask_restful import Api, Resource
from flask_migrate import Migrate
from marshmallow import ValidationError

from config import db, bcrypt
from models import User, Note
from schemas import SignupSchema, NoteSchema

app = Flask(__name__)

app.config["SECRET_KEY"] = "dev-secret-key-change-me"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
bcrypt.init_app(app)
migrate = Migrate(app, db)
api = Api(app)

def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.query.get(user_id)


class Signup(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        try:
            data = SignupSchema().load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        if User.query.filter_by(username=data["username"]).first():
            return {"error": "Username already taken."}, 422

        user = User(username=data["username"])
        user.set_password(data["password"])
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        return user.to_dict(), 201


class Login(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get("username")
        password = data.get("password")

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            return user.to_dict(), 200

        return {"error": "Invalid username or password."}, 401


class Logout(Resource):
    def delete(self):
        if not session.get("user_id"):
            return {"error": "Not logged in."}, 401
        session.pop("user_id", None)
        return "", 204


class Me(Resource):
    def get(self):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401
        return user.to_dict(), 200


class NoteList(Resource):
    def get(self):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401

        try:
            page = int(request.args.get("page", 1))
            per_page = int(request.args.get("per_page", 10))
        except ValueError:
            return {"error": "page and per_page must be integers."}, 400

        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 1
        if per_page > 100:
            per_page = 100

        query = Note.query.filter_by(user_id=user.id).order_by(Note.created_at.desc())
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "notes": [n.to_dict() for n in paginated.items],
            "meta": {
                "page": paginated.page,
                "per_page": paginated.per_page,
                "total": paginated.total,
                "total_pages": paginated.pages,
                "has_next": paginated.has_next,
                "has_prev": paginated.has_prev,
            },
        }, 200

    def post(self):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401

        data = request.get_json(silent=True) or {}
        try:
            data = NoteSchema().load(data)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        note = Note(
            title=data["title"],
            content=data["content"],
            category=data["category"],
            user_id=user.id,
        )
        db.session.add(note)
        db.session.commit()
        return note.to_dict(), 201


class NoteDetail(Resource):
    def _get_owned_note(self, note_id, user):
        """Fetch the note only if it belongs to the current user."""
        return Note.query.filter_by(id=note_id, user_id=user.id).first()

    def get(self, note_id):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401

        note = self._get_owned_note(note_id, user)
        if not note:
            return {"error": "Note not found."}, 404
        return note.to_dict(), 200

    def patch(self, note_id):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401

        note = self._get_owned_note(note_id, user)
        if not note:
            return {"error": "Note not found."}, 404

        data = request.get_json(silent=True) or {}
        try:
            data = NoteSchema().load(data, partial=True)
        except ValidationError as err:
            return {"errors": err.messages}, 422

        for field, value in data.items():
            setattr(note, field, value)

        db.session.commit()
        return note.to_dict(), 200

    def delete(self, note_id):
        user = current_user()
        if not user:
            return {"error": "Unauthorized."}, 401

        note = self._get_owned_note(note_id, user)
        if not note:
            return {"error": "Note not found."}, 404

        db.session.delete(note)
        db.session.commit()
        return "", 204


api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(Me, "/me")
api.add_resource(NoteList, "/notes")
api.add_resource(NoteDetail, "/notes/<int:note_id>")


if __name__ == "__main__":
    app.run(port=5555, debug=True)