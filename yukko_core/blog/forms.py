from django import forms
from .models import Post, Comment, SiteSettings


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Заголовок нового поста...'}),
            'content': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Текст поста...'}),
        }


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


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            'about_title', 'about_text',
            'show_about', 'show_stats', 'show_comments', 'widgets_order',
            'sidebar_position', 'container_width', 'sidebar_width',
            'post_image_height', 'post_image_fit', 'card_radius', 'posts_gap',
            'show_comments_badge', 'comments_icon_size', 'show_readmore',
            'accent_dark', 'accent_light',
        ]
        widgets = {
            'about_title': forms.TextInput(),
            'about_text': forms.Textarea(attrs={'rows': 3}),
            'widgets_order': forms.HiddenInput(),
            'container_width': forms.NumberInput(attrs={'type': 'range', 'min': 720, 'max': 1400, 'step': 20}),
            'sidebar_width': forms.NumberInput(attrs={'type': 'range', 'min': 220, 'max': 420, 'step': 10}),
            'post_image_height': forms.NumberInput(attrs={'type': 'range', 'min': 120, 'max': 360, 'step': 8}),
            'card_radius': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 28, 'step': 2}),
            'posts_gap': forms.NumberInput(attrs={'type': 'range', 'min': 12, 'max': 48, 'step': 4}),
            'comments_icon_size': forms.NumberInput(attrs={'type': 'range', 'min': 10, 'max': 20, 'step': 1}),
            'accent_dark': forms.TextInput(attrs={'type': 'color'}),
            'accent_light': forms.TextInput(attrs={'type': 'color'}),
        }
