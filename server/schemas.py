from marshmallow import Schema, fields, validate


class SignupSchema(Schema):
    username = fields.String(required=True, validate=validate.Length(min=3, max=80))
    password = fields.String(required=True, validate=validate.Length(min=6))


class NoteSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=1, max=120))
    content = fields.String(load_default="")
    category = fields.String(load_default="general")
