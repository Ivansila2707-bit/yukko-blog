from django import forms
from .models import Comment, SiteSettings, Post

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

class PostCreateForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'tags', 'content', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Заголовок поста'}),
            'tags': forms.TextInput(attrs={'placeholder': 'Например: мысли, код, игры'}),
            'content': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Текст поста...'}),
        }

class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            'about_title', 'about_text', 'footer_text',
            'show_about', 'show_stats', 'show_comments', 'widgets_order',
            'show_left_nav', 'show_search', 'show_tags', 'left_sidebar_width',
            'sidebar_position', 'bg_pattern', 'container_width', 'sidebar_width',
            'post_image_height', 'post_image_fit', 'card_radius', 'posts_gap',
            'show_likes', 'show_comments_badge', 'comments_icon_size', 'show_readmore',
            'accent_dark', 'accent_light',
        ]
        widgets = {
            'about_title': forms.TextInput(),
            'about_text': forms.Textarea(attrs={'rows': 3}),
            'footer_text': forms.TextInput(),
            'widgets_order': forms.HiddenInput(),
            'left_sidebar_width': forms.NumberInput(attrs={'type': 'range', 'min': 180, 'max': 320, 'step': 10}),
            'container_width': forms.NumberInput(attrs={'type': 'range', 'min': 860, 'max': 1600, 'step': 20}),
            'sidebar_width': forms.NumberInput(attrs={'type': 'range', 'min': 220, 'max': 420, 'step': 10}),
            'post_image_height': forms.NumberInput(attrs={'type': 'range', 'min': 140, 'max': 420, 'step': 8}),
            'card_radius': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 28, 'step': 2}),
            'posts_gap': forms.NumberInput(attrs={'type': 'range', 'min': 12, 'max': 48, 'step': 4}),
            'comments_icon_size': forms.NumberInput(attrs={'type': 'range', 'min': 10, 'max': 22, 'step': 1}),
            'accent_dark': forms.TextInput(attrs={'type': 'color'}),
            'accent_light': forms.TextInput(attrs={'type': 'color'}),
        }
