import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from projects.models import Project, ProjectImage
from services.models import Service


@pytest.mark.django_db
def test_project_image_rotated_by_exif(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    service = Service.objects.create(title="Roof")
    project = Project.objects.create(title="Test", service=service)
    img = Image.new("RGB", (200, 100))
    exif = Image.Exif()
    exif[0x0112] = 6
    buffer = io.BytesIO()
    img.save(buffer, "JPEG", exif=exif)
    photo = ProjectImage.objects.create(
        project=project, image=SimpleUploadedFile("photo.jpg", buffer.getvalue())
    )
    saved = Image.open(photo.image.path)
    assert saved.size == (100, 200)
