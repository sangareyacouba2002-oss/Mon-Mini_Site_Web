from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.urls import reverse
from phonenumber_field.modelfields import PhoneNumberField


# Create your models here.

class BlogPost(models.Model):
    author = models.ForeignKey(User, on_delete = models.SET_NULL, null = True)
    VISIBILITE_CHOICES = [('PUBLIC', 'Public'), ('AMIS', 'Ami uniquement'), ('PRIVE', 'Moi uniquement')]
    video = models.FileField(upload_to='Videos', blank=True, null=True)
    visibilite = models.CharField(max_length=10, choices=VISIBILITE_CHOICES, default='AMIS', blank=True)
    title = models.CharField(max_length=100, unique = True, verbose_name="Titre")
    slug = models.SlugField(blank=True, unique=True)
    likes = models.ManyToManyField(User, related_name="likes",blank=True)
    published = models.BooleanField(default=False, verbose_name="Publier")
    last_updated = models.DateTimeField(auto_now=True)
    date = models.DateField(blank=True, null=True)
    content= models.TextField(blank=True,verbose_name="contenu")
    image = models.ImageField(blank=True, upload_to='blog', null=True)

    class Meta:
        ordering = ["-date",]
        verbose_name = "Article"


    def save(self,*args,**kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        super().save(*args,**kwargs)
    def __str__(self):
        return self.title
    @property
    def author_or_default(self):
        return self.author.username if self.author else "L'auteur inconu"
    @property
    def get_absolute_url(self):
        return reverse("app:home")


class Commentaire(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name ="comments")
    content = models.TextField()
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user}-{self.post}"


class Profile:
    pass