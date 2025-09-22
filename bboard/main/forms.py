from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from captcha.fields import CaptchaField
from .models import User, Comment, Announcement


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["name", "email", "password1", "password2"]

class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email")
    captcha = CaptchaField(label="Введите код с картинки")

    class Meta: 
        model = User
        fields = ["email", "password", 'captcha']
        
class ChangeNameForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name']
        labels = {'name': 'Новое имя'}        
        
class ChangeEmailForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email']
        labels = {'email': 'Новый email'}

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Этот email уже используется")
        return email

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'category', 'heading', 'description', 'price', 'image', 'location']
        labels = {
            'title': 'Название',
            'category': 'Категория',
            'heading': 'Подкатегория',
            'description': 'Описание',
            'price': 'Цена',
            'image': 'Фотография',
            'location': 'Место продажи',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        category = self.data.get('category') or getattr(self.instance, 'category', None)
        if category:
            self.fields['heading'].widget = forms.Select(
                choices=Announcement.HEADING_CHOICES.get(category, [])
            )
        else:
            # по умолчанию пусто
            self.fields['heading'].widget = forms.Select(choices=[])
            
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Оставьте комментарий..."
            }),
        }
        labels = {
            "content": ""
        }