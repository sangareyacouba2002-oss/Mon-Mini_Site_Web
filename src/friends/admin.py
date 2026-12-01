from django.contrib import admin
from .models import ProfileUser

@admin.register(ProfileUser)
class ProfileUserAdmin(admin.ModelAdmin):
    list_display = ('user', 'photo_profile')
    list_select_related = ('user',)

# Register your models here.
