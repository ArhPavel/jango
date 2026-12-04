import os
from django import forms
from django.core.exceptions import ValidationError
from catalog.models import Product, Category


class StyleFormMixin:
    """Миксин для автоматической стилизации полей формы под Bootstrap"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'


class ProductForm(StyleFormMixin, forms.ModelForm):
    FORBIDDEN_WORDS = (
        'казино', 'криптовалюта', 'крипта', 'биржа',
        'дешево', 'бесплатно', 'обман', 'полиция', 'радар'
    )

    class Meta:
        model = Product
        fields = ('name', 'description', 'price', 'image', 'category')

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            for word in self.FORBIDDEN_WORDS:
                if word in name.lower():
                    raise ValidationError(f'Название не может содержать запрещённое слово: "{word}".')
        return name

    def clean_description(self):
        description = self.cleaned_data.get('description')
        if description:
            for word in self.FORBIDDEN_WORDS:
                if word in description.lower():
                    raise ValidationError(f'Описание не может содержать запрещённое слово: "{word}".')
        return description

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise ValidationError('Цена продукта не может быть отрицательной.')
        return price

    def clean_image(self):
        image = self.cleaned_data.get('image')
        # Проверяем только если загружен новый файл (у свежего UploadedFile есть атрибут content_type)
        if image and hasattr(image, 'content_type'):
            # 1. Проверка размера: не более 5 МБ
            max_size = 5 * 1024 * 1024
            if image.size > max_size:
                raise ValidationError('Размер изображения не должен превышать 5 МБ.')

            # 2. Проверка формата: только JPEG или PNG
            valid_extensions = ('.jpg', '.jpeg', '.png')
            valid_mime_types = ('image/jpeg', 'image/png')
            ext = os.path.splitext(image.name)[1].lower()

            if ext not in valid_extensions or image.content_type not in valid_mime_types:
                raise ValidationError('Допустимы только изображения в формате JPEG или PNG.')

        return image


class ProductModeratorForm(StyleFormMixin, forms.ModelForm):
    """Форма для модератора: доступно только управление публикацией"""
    class Meta:
        model = Product
        fields = ('is_published',)

class CategoryForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'description')
