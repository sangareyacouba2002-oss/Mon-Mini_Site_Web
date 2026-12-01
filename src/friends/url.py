
from django.urls import path

from app.views import my_profile
from friends.views import \
    SendFriendRequestView, RejectFriendRequestView, AcceptFriendRequestView, RemoveFriendView, NotificationListView, \
    ConversationView, FriendListView, InboxView, SendMessageView, ListeAmisView, cancel_ask, ProfileUpdateView, \
    UserProfileDetailView

app_name ="friends"

urlpatterns = [
    path('amis/', FriendListView.as_view(),name='friends_list'),
    path('my_profile/',ProfileUpdateView.as_view(), name='my_profile'),
    path('profile/<str:username>/',UserProfileDetailView.as_view(), name='user_profile'),
    path('nouveau/',ListeAmisView.as_view(), name='liste_amis'),
    path('inbox/', InboxView.as_view(),name='inbox'),
    path('demande/annuler/<int:pk>/', cancel_ask, name='cancel_ask'),
    path('envoyer/<int:pk>/',SendFriendRequestView.as_view(), name='send_friend_request'),
    path('refuser/<int:pk>/',RejectFriendRequestView.as_view(), name='reject_friend_request'),
    path('accepter/<int:pk>/',AcceptFriendRequestView.as_view(), name='accept_request'),
    path('retirer/<int:user_id>/',RemoveFriendView.as_view(), name='remove_friend'),
    path('notification/', NotificationListView.as_view(),name='notifications'),
    path('messages/<int:user_id>/', SendMessageView.as_view(), name='send_message'),
    path('conversation/<int:user_id>/',ConversationView.as_view(), name='conversation'),

]