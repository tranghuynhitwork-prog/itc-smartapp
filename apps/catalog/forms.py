from django import forms

from .models import Category


class ProductSearchForm(forms.Form):
    keyword = forms.CharField(label="Từ khóa", required=False, max_length=200)
    category = forms.ModelChoiceField(
        label="Danh mục", queryset=Category.objects.all(), required=False, empty_label="Tất cả"
    )
    min_price = forms.DecimalField(label="Giá từ", required=False, min_value=0, max_digits=12, decimal_places=0)
    max_price = forms.DecimalField(label="Giá đến", required=False, min_value=0, max_digits=12, decimal_places=0)

    def clean(self):
        data = super().clean()
        low, high = data.get("min_price"), data.get("max_price")
        if low is not None and high is not None and low > high:
            raise forms.ValidationError("Giá từ phải nhỏ hơn hoặc bằng giá đến.")
        return data
