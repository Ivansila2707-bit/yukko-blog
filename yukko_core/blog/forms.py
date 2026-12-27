from django import forms
from .models import Post, Comment, SiteSettings, UserProfile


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


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'content', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Заголовок поста...'}),
            'content': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Текст поста (поддерживается Markdown: **жирный**, *курсив*, - список, > цитата, [ссылка](https://...))...',
            }),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio']
        widgets = {
            'bio': forms.TextInput(attrs={'placeholder': 'Короткая подпись о себе...'}),
        }


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            'about_title', 'about_text', 'footer_text',
            'show_left_nav', 'show_about', 'show_stats', 'show_comments', 'widgets_order',
            'sidebar_position', 'bg_pattern',
            'container_width', 'left_sidebar_width', 'sidebar_width',
            'post_image_height', 'post_image_fit',
            'card_radius', 'posts_gap',
            'show_comments_icon', 'comments_icon_size', 'show_readmore',
            'accent_dark', 'accent_light',
        ]
        widgets = {
            'about_title': forms.TextInput(),
            'about_text': forms.Textarea(attrs={'rows': 3}),
            'footer_text': forms.TextInput(),
            'widgets_order': forms.HiddenInput(),
            'container_width': forms.NumberInput(attrs={'type': 'range', 'min': 720, 'max': 1500, 'step': 20}),
            'left_sidebar_width': forms.NumberInput(attrs={'type': 'range', 'min': 180, 'max': 340, 'step': 10}),
            'sidebar_width': forms.NumberInput(attrs={'type': 'range', 'min': 220, 'max': 420, 'step': 10}),
            'post_image_height': forms.NumberInput(attrs={'type': 'range', 'min': 120, 'max': 420, 'step': 8}),
            'card_radius': forms.NumberInput(attrs={'type': 'range', 'min': 0, 'max': 28, 'step': 2}),
            'posts_gap': forms.NumberInput(attrs={'type': 'range', 'min': 12, 'max': 48, 'step': 4}),
            'comments_icon_size': forms.NumberInput(attrs={'type': 'range', 'min': 10, 'max': 24, 'step': 1}),
            'accent_dark': forms.TextInput(attrs={'type': 'color'}),
            'accent_light': forms.TextInput(attrs={'type': 'color'}),
        }
