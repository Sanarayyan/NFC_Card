from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # User dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('card/<str:code>/edit/', views.card_editor_view, name='card_editor'),
    path('card/<str:code>/publish/', views.card_publish_view, name='card_publish'),

    # Public profile (NFC tap lands here)
    path('c/<str:code>/', views.public_profile_view, name='public_profile'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
