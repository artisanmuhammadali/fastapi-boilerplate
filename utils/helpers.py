import os
import uuid
import shutil

import secrets
import string

from fastapi import UploadFile, HTTPException, status
from core.env import env

class Helper:

    UPLOAD_PATH = "uploads"

    @staticmethod
    def save_image(
        file: UploadFile,
        folder: str = "profile",
        old_file: str | None = None,
    ):

        allowed_types = [
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/jpg",
        ]

        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JPG, JPEG, PNG and WEBP images are allowed.",
            )

        # Check file size (5 MB)
        max_size = 5 * 1024 * 1024

        file.file.seek(0, os.SEEK_END)
        size = file.file.tell()
        file.file.seek(0)

        if size > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size cannot exceed 5 MB.",
            )

        extension = os.path.splitext(file.filename)[1].lower()

        filename = f"{uuid.uuid4().hex}{extension}"

        directory = os.path.join(
            Helper.UPLOAD_PATH,
            folder,
        )

        os.makedirs(
            directory,
            exist_ok=True,
        )

        file_path = os.path.join(
            directory,
            filename,
        )

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer,
            )

        # delete old image
        if old_file and os.path.exists(old_file):
            os.remove(old_file)

        return env.APP_URL + "/" + file_path.replace("\\", "/")
    

    def generate_password(length: int = 12) -> str:
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"

        while True:
            password = "".join(secrets.choice(alphabet) for _ in range(length))

            if (
                any(c.islower() for c in password)
                and any(c.isupper() for c in password)
                and any(c.isdigit() for c in password)
                and any(c in "!@#$%^&*" for c in password)
            ):
                return password