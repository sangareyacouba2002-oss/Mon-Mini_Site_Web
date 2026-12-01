from os import link

from django.contrib.auth.models import User
from django.db.models import Q,Count
from django.urls import reverse

from friends.models import Friendship, Notification, Conversation

def get_friends(user):
    friendships = Friendship.objects.filter(
        Q(requester=user, status='accepted')|Q(receiver=user, status='accepted')
    ).select_related('requester', 'receiver')
    print("Relation trouvée :",friendships.values('requester__username', 'receiver__username', 'status'))
    friend_ids =[]
    for fs in friendships:
        if fs.requester == user:
            friend_ids.append(fs.receiver.id)
        else:
            friend_ids.append(fs.requester.id)
    print("IDs amis:", friend_ids)
    return User.objects.filter(id__in=friend_ids)

def get_friendship_status(user1, user2):

    if user1 == user2:
        return 'self'
    try:
        fs = Friendship.objects.get(requester=user1, receiver=user2)
        return 'pending_sent' if fs.status=='pending' else 'friends'
    except Friendship.DoesNotExist:
        pass

    try:
        fs = Friendship.objects.get(requester=user2, receiver=user1)
        return 'pending_sent' if fs.status == 'pending' else 'friends'
    except Friendship.DoesNotExist:
        return None

def send_friend_request(requester, receiver):
    if requester == receiver:
        return None, " Tu ne peux pas t'ajouter toi-meme"
    friendship_exist= Friendship.objects.filter(
        Q(requester=requester, receiver=receiver) |
        Q(requester=receiver, receiver=requester)
    ).exists()
    if friendship_exist:
        return None,"Une relaton existe deja"

    friendship = Friendship.objects.create(requester=requester, receiver=receiver,status='pending')
    Notification.objects.create(recipient=receiver,
                                sender=requester,
                                type='friend_request',
                                link=reverse('friends:friends_list'),
                                message=f"{requester.username} vous a envoyé une demande d'amitier",)

    return friendship, "Demande envoyée"
def get_or_create_conversation(user1, user2):
     is_friend = Friendship.objects.filter(Q(requester=user1, receiver=user2, status='accepted')|
                                           Q(requester=user2, receiver=user1, status='accepted'),
                                         ).exists()
     if not is_friend:
         return None

     conversation = Conversation.objects.filter(participants= user1).filter(participants= user2).distinct().first()

     if not conversation:

        conversation= Conversation.objects.create()
        conversation.participants.add(user1, user2)
     return conversation


