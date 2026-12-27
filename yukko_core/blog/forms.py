from django import forms
from .models import Comment, SiteSettings


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Написать комментарий...',
            })
        }


class ColorField(forms.CharField):
    """Принимает #rrggbb, приводит к нижнему регистру."""

    def __init__(self, **kwargs):
        kwargs.setdefault('max_length', 7)
        super().__init__(**kwargs)

    def clean(self, value):
        value = (value or '').strip().lower()
        if value and not value.startswith('#'):
            value = '#' + value
        return super().clean(value)


class SiteSettingsForm(forms.ModelForm):
    """Форма для админ-панели дизайна /studio/."""
    COLOR_FIELDS = [f'{t}_{k}' for t in ('dark', 'light')
                    for k in ('bg', 'surface', 'text', 'muted', 'line', 'accent', 'accent_text')]
    RANGE_SPECS = {
        'radius': (0, 2, 0.05),
        'shadow': (0, 60, 1),
        'font_size': (0.75, 1.5, 0.05),
        'card_padding': (0.5, 3, 0.05),
        'image_height': (8, 30, 0.5),
        'title_size': (0.9, 2.5, 0.05),
        'content_width': (480, 1200, 16),
    }

    class Meta:
        model = SiteSettings
        exclude = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.COLOR_FIELDS:
            old = self.fields[name]
            self.fields[name] = ColorField(label=old.label, required=False, initial=old.initial,
                                           widget=forms.TextInput(attrs={'type': 'color'}))
        for name, (mn, mx, st) in self.RANGE_SPECS.items():
            self.fields[name].widget = forms.NumberInput(
                attrs={'type': 'range', 'min': mn, 'max': mx, 'step': st})

    def clean(self):
        data = {}
        for name in self.COLOR_FIELDS:
            value = self.cleaned_data.get(name) or ''
            if len(value) != 7 or value[0] != '#' or \
                    any(c not in '0123456789abcdef' for c in value[1:]):
                raise forms.ValidationError(f'Цвет «{self.fields[name].label}» должен быть в формате #rrggbb.')
            data[name] = value
        self.cleaned_data.update(data)
        return self.cleaned_data