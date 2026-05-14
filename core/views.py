from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django import forms
from .models import Card


# ─────────────────────────────────────────────
# Forms
# ─────────────────────────────────────────────

class SignupForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput, label="Password")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already taken.")
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', "Passwords do not match.")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


TEMPLATE_CHOICES = [
    ('BASIC', 'Basic Professional'),
    ('MODERN', 'Modern Minimalist'),
    ('CREATIVE', 'Creative Portfolio'),
]

class CardProfileForm(forms.ModelForm):
    template = forms.ChoiceField(choices=TEMPLATE_CHOICES, widget=forms.RadioSelect)

    class Meta:
        model = Card
        fields = [
            'template', 'full_name', 'job_title', 'bio',
            'email', 'phone', 'website', 'linkedin', 'instagram',
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }


# ─────────────────────────────────────────────
# Auth Views
# ─────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = User.objects.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password1'],
        )
        login(request, user)
        messages.success(request, f"Welcome, {user.username}! Your account has been created.")
        return redirect('dashboard')

    return render(request, 'registration/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password'],
        )
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─────────────────────────────────────────────
# User Dashboard Views
# ─────────────────────────────────────────────

@login_required
def dashboard_view(request):
    cards = request.user.cards.all().order_by('-created_at')
    return render(request, 'user/dashboard.html', {'cards': cards})


@login_required
def card_editor_view(request, code):
    card = get_object_or_404(Card, code=code, owner=request.user)
    form = CardProfileForm(request.POST or None, instance=card)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Card updated successfully!")
        return redirect('card_editor', code=code)

    return render(request, 'user/card_editor.html', {'card': card, 'form': form})


@login_required
def card_publish_view(request, code):
    card = get_object_or_404(Card, code=code, owner=request.user)
    if request.method == 'POST':
        if not card.full_name:
            messages.error(request, "Please fill in at least your name before publishing.")
            return redirect('card_editor', code=code)
        card.status = 'ACTIVE'
        card.save()
        messages.success(request, "🎉 Your card is now live!")
        return redirect('card_editor', code=code)
    return redirect('card_editor', code=code)


# ─────────────────────────────────────────────
# Public Profile View
# ─────────────────────────────────────────────

def public_profile_view(request, code):
    card = get_object_or_404(Card, code=code)

    if card.status != 'ACTIVE':
        return render(request, 'public/not_active.html', {'code': code})

    return render(request, f'public/templates/{card.template.lower()}.html', {'card': card})
