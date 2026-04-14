from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import SecureFile
from .services import upload_service
from .utils import decrypt_file
import bcrypt
import mimetypes


@login_required
def upload_view(request):
    if request.method == "POST":
        file = request.FILES['file']
        password = request.POST['password']

        obj = upload_service(file, password, request.user)

        return JsonResponse({
            "link": f"/download/{obj.id}/"
        })

    return render(request, "upload.html")


@login_required
def dashboard(request):
    # 🔥 Auto delete expired files
    SecureFile.objects.filter(expires_at__lt=timezone.now()).delete()

    files = SecureFile.objects.filter(user=request.user)

    return render(request, "dashboard.html", {"files": files})


def download_view(request, file_id):
    try:
        obj = SecureFile.objects.get(id=file_id)

        # ❌ Expiry check
        if obj.is_expired():
            obj.delete()
            return JsonResponse({"error": "File expired"})

        # ❌ Download limit check
        if obj.download_count >= obj.max_downloads:
            return JsonResponse({"error": "Download limit reached"})

        if request.method == "POST":
            password = request.POST['password']

            if not bcrypt.checkpw(password.encode(), obj.password_hash.encode()):
                return JsonResponse({"error": "Wrong password"})

            encrypted_data = obj.file.read()
            decrypted_data = decrypt_file(encrypted_data, obj.encryption_key)

            # 🔥 Increase count
            obj.download_count += 1
            obj.save()

            # 🔥 Delete after last download
            if obj.download_count >= obj.max_downloads:
                obj.delete()

            filename = obj.file.name.replace(".enc", "")
            content_type, _ = mimetypes.guess_type(filename)

            response = HttpResponse(decrypted_data, content_type=content_type)
            response['Content-Disposition'] = f'attachment; filename="{filename}"'

            return response

        return render(request, "download.html")

    except SecureFile.DoesNotExist:
        return JsonResponse({"error": "File not found"})