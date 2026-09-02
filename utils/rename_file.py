from django.core.files.uploadedfile import UploadedFile

from utils.file_name import generate_unique_filename


def rename_uploaded_file(file):
    if not file:
        return None

    file.name = generate_unique_filename(file)

    return file