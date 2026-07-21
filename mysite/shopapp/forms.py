from django import forms
from .models import Product


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "description", "discount", "preview"

    images = MultipleImageField(required=False, label="Images")


class CSVImportForm(forms.Form):
    csv_file = forms.FileField()


class OrderImportForm(forms.Form):
    file = forms.FileField(
        label="Файл с заказами (CSV / JSON / XML)",
    )

    def clean_file(self):
        file = self.cleaned_data['file']
        allowed_ext = ('.csv', '.json', '.xml')

        if not file.name.lower().endswith(allowed_ext):
            raise forms.ValidationError(
                'Поддерживаются только файлы .csv, .json, .xml'
            )
        return file
