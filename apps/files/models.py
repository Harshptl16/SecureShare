import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class SecureFile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    file = models.FileField(upload_to='encrypted/')
    encryption_key = models.BinaryField()
    password_hash = models.CharField(max_length=255)

    download_count = models.IntegerField(default=0)
    max_downloads = models.IntegerField(default=1)

    expires_at = models.DateTimeField()  

    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.expires_at