from django import forms
from .models import Post, Comment, Profile


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "content", "created_at", "updated_at", "media"]


class PostSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Пошук",
        widget=forms.TextInput(attrs={"placeholder": "Пошук постів..."}),
    )


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content", "media"]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "avatar"]