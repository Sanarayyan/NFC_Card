from django.db import models
from django.contrib.auth.models import User
import string
import random

def generate_unique_code(length=6):
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ346789"
    return ''.join(random.choice(chars) for _ in range(length))

class CardDesign(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='card_designs/', help_text="Upload the physical card design image.")
    theme_color = models.CharField(max_length=7, default='#6c63ff', help_text="Primary color for the profile page (Hex).")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Card(models.Model):
    STATUS_CHOICES = [
        ('UNASSIGNED', 'Unassigned'),
        ('CLAIMED', 'Claimed'),
        ('ACTIVE', 'Active'),
    ]

    TEMPLATE_CHOICES = [
        ('BASIC', 'Basic Professional'),
        ('MODERN', 'Modern Minimalist'),
        ('CREATIVE', 'Creative Portfolio'),
    ]

    code = models.CharField(max_length=10, unique=True)
    design = models.ForeignKey(CardDesign, on_delete=models.SET_NULL, null=True, blank=True, related_name='cards')
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='cards')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='UNASSIGNED')
    
    # Profile Data
    template = models.CharField(max_length=20, choices=TEMPLATE_CHOICES, default='BASIC')
    full_name = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Card {self.code} ({self.status})"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('public_profile', args=[self.code])
