from django.test import TestCase

from .models import Notice


class NoticeTimestampTests(TestCase):
    def test_notice_has_created_and_updated_timestamps(self):
        notice = Notice.objects.create(
            title="Notice",
            content="Content",
        )

        self.assertIsNotNone(notice.created_at)
        self.assertIsNotNone(notice.updated_at)
