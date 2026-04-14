import bcrypt
from datetime import timedelta
from django.utils import timezone
from django.core.files.base import ContentFile
from .models import SecureFile
from .utils import generate_key, encrypt_file


def upload_service(file, password, user):
    key = generate_key()
    encrypted_data = encrypt_file(file.read(), key)

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    obj = SecureFile.objects.create(
        user=user,
        encryption_key=key,
        password_hash=hashed,
        expires_at=timezone.now() + timedelta(hours=24),
        max_downloads=1
    )

    obj.file.save(file.name + ".enc", ContentFile(encrypted_data))
    return obj