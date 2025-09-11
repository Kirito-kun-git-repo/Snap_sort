import mongoengine as me
import uuid
from django.contrib.auth.hashers import make_password
from mongoengine import Document, StringField, ListField, DictField, BooleanField

class User(me.Document):
    user_id = me.StringField(default=lambda: str(uuid.uuid4()), unique=True)
    username = me.StringField(required=True, unique=True)
    password = me.StringField(required=True)  # hashed password
    profile_photo_url = me.StringField()
    is_admin = me.BooleanField(default=False)  # New field

    meta = {'collection': 'users'}

    def set_password(self, raw_password):
        self.password = make_password(raw_password)


class Event(Document):
    event_name = StringField(required=True, unique=True)
    photos = ListField(DictField())  # Each dict = {"photo_id": str, "photo_url": str}

    meta = {'collection': 'events'}
