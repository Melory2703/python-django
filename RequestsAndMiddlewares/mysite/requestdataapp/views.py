from django.core.files.storage import FileSystemStorage
from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.conf import settings
import os

ALLOWED_MIME_TYPES = ['image/jpeg', 'application/pdf']

def process_get_view(request: HttpRequest) -> HttpResponse:
    a = request.GET.get("a", "")
    b = request.GET.get("b", "")
    result = a + b
    context = {
        "a": a,
        "b": b,
        "result": result,
    }
    return render(request, "requestdataapp/request-query-params.html", context=context)


def user_form(request: HttpRequest) -> HttpResponse:
    return render(request, "requestdataapp/user-bio-form.html")


def handle_file_upload(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        file = request.FILES.get("myfile")
        if not file:
            return HttpResponseBadRequest("Файл не выбран.")

        max_size_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if file.size > max_size_bytes:
            return HttpResponseBadRequest("Превышен допустимый размер файла (1 МБ).")

        if file.content_type not in ALLOWED_MIME_TYPES:
            return HttpResponseBadRequest("Недопустимый тип файла.")

        location = os.path.join(settings.MEDIA_ROOT, 'requestdataapp/files')
        fs = FileSystemStorage(location=location)
        filename = fs.save(fs.get_valid_name(file.name), file)
        print("saved file", filename)

    return render(request, "requestdataapp/file-upload.html")
