from django.core.exceptions import ValidationError


def validate_image_size(image):
    if image.size > 2 * 1024 * 1024:
        raise ValidationError('Ảnh tối đa 2 MB.')
