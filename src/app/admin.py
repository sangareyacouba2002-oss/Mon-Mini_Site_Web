from django.contrib import admin
from app.models import BlogPost


# Register your models here.
@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title","published","date", "last_updated","author")
    list_editable = ("published",)