

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import ProfileUser

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        ProfileUser.objects.create(user = instance,
                                   telephone = '',
                                   lieu_naissance = '',
                                   ville = '',
                                   website = '',
                                   bio = '',
                                   date_naissance = '2000-01-01',)