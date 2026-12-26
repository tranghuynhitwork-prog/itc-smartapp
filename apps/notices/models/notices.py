from pathlib import Path
from uuid import uuid4

from django.db import models

from apps.core.models import TimeStampedModel
from apps.notices.validators import validate_image_size


def notice_cover_path(instance, filename):
    return f'notices/{uuid4().hex}{Path(filename).suffix.lower()}'


class Notice(TimeStampedModel):
    """Notification item displayed on the ITC SmartApp portal."""

    title = models.CharField("Tiêu đề", max_length=200)
    content = models.TextField("Nội dung")
    is_published = models.BooleanField("Công khai", default=True)
    cover_image = models.ImageField(
        "Ảnh bìa", upload_to=notice_cover_path, blank=True,
        validators=[validate_image_size],
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
