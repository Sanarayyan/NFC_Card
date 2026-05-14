import csv
from django.contrib import admin
from django.contrib.auth.models import User
from django.urls import path
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django import forms
from django.contrib import messages
from .models import Card, CardDesign, generate_unique_code

@admin.register(CardDesign)
class CardDesignAdmin(admin.ModelAdmin):
    list_display = ('name', 'theme_color', 'created_at')

class BatchGenerateForm(forms.Form):
    count = forms.IntegerField(min_value=1, max_value=1000, initial=100)
    design = forms.ModelChoiceField(queryset=CardDesign.objects.all(), required=False, help_text="Select a design for this batch.")
    base_url = forms.URLField(initial="https://nfc.example.com/")

@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ('code', 'design', 'get_owner_email', 'status', 'created_at')
    list_filter = ('design', 'status', 'template')
    search_fields = ('code', 'owner__email', 'owner__username', 'full_name')

    def get_owner_email(self, obj):
        return obj.owner.email if obj.owner else "-"
    get_owner_email.short_description = 'Customer Email'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "owner":
            kwargs["queryset"] = User.objects.all()
            field = super().formfield_for_foreignkey(db_field, request, **kwargs)
            # Make the dropdown show Email instead of Username
            field.label_from_instance = lambda obj: f"{obj.email} ({obj.username})" if obj.email else obj.username
            return field
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    fieldsets = (
        ('System Info', {
            'fields': ('code', 'design', 'status', 'owner')
        }),
        ('Digital Identity (Manual Entry)', {
            'fields': ('template', 'full_name', 'job_title', 'bio'),
            'description': 'Enter the customer details here after purchase.'
        }),
        ('Contact & Social Links', {
            'fields': ('email', 'phone', 'website', 'linkedin', 'instagram')
        }),
    )
    
    change_list_template = "admin/core/card/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('generate-batch/', self.admin_site.admin_view(self.generate_batch), name='generate-batch'),
        ]
        return custom_urls + urls

    def generate_batch(self, request):
        if request.method == 'POST':
            form = BatchGenerateForm(request.POST)
            if form.is_valid():
                count = form.cleaned_data['count']
                design = form.cleaned_data['design']
                base_url = form.cleaned_data['base_url'].rstrip('/') + '/'
                
                new_cards = []
                generated_codes = set()
                existing_codes = set(Card.objects.values_list('code', flat=True))
                
                while len(new_cards) < count:
                    code = generate_unique_code()
                    if code not in existing_codes and code not in generated_codes:
                        new_cards.append(Card(code=code, design=design, status='UNASSIGNED'))
                        generated_codes.add(code)
                
                Card.objects.bulk_create(new_cards)
                
                response = HttpResponse(content_type='text/csv')
                response['Content-Disposition'] = f'attachment; filename="nfc_cards_batch.csv"'
                writer = csv.writer(response)
                writer.writerow(['Code', 'Full URL'])
                for card in new_cards:
                    writer.writerow([card.code, f"{base_url}{card.code}/"])
                
                messages.success(request, f"Successfully generated {count} unique codes.")
                return response
        else:
            form = BatchGenerateForm()

        context = {
            **self.admin_site.each_context(request),
            'form': form,
            'title': 'Generate Batch of NFC Cards',
        }
        return render(request, "admin/core/batch_generate.html", context)
