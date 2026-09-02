import uuid
import os


def generate_unique_filename(file):
    extension = os.path.splitext(file.name)[1].lower()

    return f"{uuid.uuid4()}{extension}"