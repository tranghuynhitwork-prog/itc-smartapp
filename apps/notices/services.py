# apps/notices/services.py
from django.db.models import QuerySet
from .models import Notice


def get_public_notices(limit: int | None = None) -> QuerySet[Notice]:
    notices = (
        Notice.objects
        .filter(is_published=True)  # Thay đổi tên trường lọc cho khớp với Notice model của bạn
        .order_by("-created_at")
    )
    return notices[:limit] if limit is not None else notices
