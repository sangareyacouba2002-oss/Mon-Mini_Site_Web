
from django.db import models
from django.db.models import Q

from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from phonenumber_field.modelfields import PhoneNumberField
from django.utils.text import slugify
from django.contrib.auth.models import User
from django.urls import reverse


class ProfileUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile_user')
    photo_profile = models.ImageField(upload_to='avatars/', default='avatars/default.png', blank=True, null=True)
    date_naissance = models.DateField(null=True, blank=True)
    lieu_naissance = models.CharField(max_length=100, blank=True)
    telephone = PhoneNumberField(blank=True, null=True, region='CI')
    ville = models.CharField(max_length=100, blank=True)
    bio = models.TextField(max_length=200, blank=True, null=True)
    couverture = models.ImageField(upload_to='banners/', default='banners/default.png', blank=True, null=True)
    website = models.URLField(max_length=200, blank=True)

    def __str__(self):
        return f" Profile de {self.user.username}"


class Friendship(models.Model):
    PENDING = 'pending'
    ACCEPTED = 'accepted'
    REJECTED = 'rejected'
    STATUS_CHOICES = [('PENDING','En attente'),('ACCEPTED', 'Accepté'),('REJECTED','Refusé')]
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='friend_requests_sent')
    receiver= models.ForeignKey(User, on_delete=models.CASCADE, related_name='friend_requests_received')
    status = models.CharField(max_length=10, choices = STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        unique_together = ('requester','receiver')
        indexes = [models.Index(fields=['requester', 'status']),
                   models.Index(fields=['receiver', 'status']),]
    def __str__(self):
        return f"{self.requester.username} -> {self.receiver.username}: {self.status}"
    @staticmethod
    def get_friends(user):
        accepted=Friendship.objects.filter(Q(requester=user)| Q(receiver=user),
                                           status=Friendship.ACCEPTED).select_related('requester','receiver')
        friends=[]
        for f in accepted:
            friends.append(f.receiver if f.requester ==user else f.requester)
        return friends
class Notification(models.Model):
    FRIEND_REQUEST = 'friend_request'
    FRIEND_ACCEPT = 'friend_accept'
    NEW_MESSAGE = 'new_message'
    TYPE_CHOICES = [(FRIEND_REQUEST,'Demande d\'ami'),
                    (FRIEND_ACCEPT ,'Demande acceptée'),
                    (NEW_MESSAGE , 'Nouveau message'),]
    recipient= models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE,null=True, blank=True)
    type = models.CharField(max_length=255,choices=TYPE_CHOICES,blank=True, null=True)
    message = models.CharField(max_length=255)
    link = models.URLField(blank=True,null=True)
    is_read = models.BooleanField(default=False)
    created_at =models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notif pour {self.recipient}: {self.message}"

class Conversation(models.Model):
    participants = models.ManyToManyField(User, related_name='conversation')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        ordering =['-updated_at']

    def __str__(self):
        return f"Conv {self.id}"
    def get_other_user(self, current_user):
        return self.participants.exclude(id=current_user.id).first()

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='send_messages')
    content= models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read= models.BooleanField(default=False)
    class Meta:
        ordering =['created_at']

    def __str__(self):
        return f"De   {self.sender.username}:{self.content[:20]}"


# Create your models here.
