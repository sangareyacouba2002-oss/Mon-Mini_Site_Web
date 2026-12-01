from itertools import count
from multiprocessing import context
from os import link

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.context_processors import messages
from django.core.mail import message
from django.db.models.aggregates import Count
from django.dispatch import receiver
from django.http import Http404, JsonResponse

from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.decorators.http import require_POST
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView, TemplateView
from django.db.models import Q, Max
from django.urls import reverse_lazy

from app.models import BlogPost, Commentaire
from friends.models import Friendship, Notification, Conversation, Message, ProfileUser
from friends.utils import get_friends, get_friendship_status, send_friend_request, get_or_create_conversation
from django.contrib import messages
from django.contrib.auth.models import User

# Create your views here.
User = get_user_model()

class FriendListView(LoginRequiredMixin, TemplateView):
      template_name = "messages/menu_amis.html"

      def get_users_with_mutuals(self, users_qs, mes_amis_ids):
          mes_amis_set = set(mes_amis_ids)
          users = list(users_qs)
          for u in users:
              amis_u = Friendship.get_friends(u)
              amis_u_ids = set([a.id for a in amis_u])
              mutual_ids = list(mes_amis_set & amis_u_ids)[:3]
              u.mutual_count = len(mutual_ids)
              u.mutual_users = User.objects.filter(id__in=mutual_ids)
          return users
      def get_context_data(self, **kwargs):
          context = super().get_context_data(**kwargs)
          user = self.request.user
          tab = self.request.GET.get('tab', 'amis')
          context['active_tab'] = tab
          mes_amis = Friendship.get_friends(user)
          mes_amis_ids = [u.id for u in mes_amis]
          # 2 Onglet Amis + avatar mutual
          context['friends'] = self.get_users_with_mutuals(mes_amis, mes_amis_ids)
          # 3. Onglet envoyees
          sent_request_qs = Friendship.objects.filter(requester = user, status=Friendship.PENDING).select_related('receiver')
          context['sent_requests'] = sent_request_qs
          sent_ids = list(sent_request_qs.values_list('receiver_id', flat=True))
          context['sent_request_ids'] = sent_ids
          # 4. Onglet Reçues + avatar mutual
          pending_qs = Friendship.objects.filter(receiver = user , status = Friendship.PENDING).select_related('requester')
          pending_sender_data = []
          for p in pending_qs :
              user_with_mutuals = self.get_users_with_mutuals([p.requester],  mes_amis_ids)
              if user_with_mutuals:
                  pending_sender_data.append({'friendship': p, 'user': user_with_mutuals[0]})
          context['pending_sender'] = pending_sender_data
          # 5 Onglet Suggestion
          exclude_ids = list(set(sent_ids + [user.id] + mes_amis_ids))
          suggestion_qs = User.objects.exclude(id__in=exclude_ids).annotate(mutual_count=Count('id',
                                                                                               filter=Q(Q(friend_requests_received__requester_id__in=mes_amis_ids,
                                                                                                                friend_requests_received__status=Friendship.ACCEPTED)|
                                                                                                        Q(friend_requests_sent__receiver_id__in=mes_amis_ids,
                                                                                                          friend_requests_sent__status=Friendship.ACCEPTED)),
                                                                                               distinct=True)).order_by('-mutual_count')[:20]
          context['user_to_add'] = self.get_users_with_mutuals(suggestion_qs, mes_amis_ids)
          return context

"""
          id_demandeur = pending_sender_qs.values_list('requester_id', flat=True)
          id_demandeur = list(id_demandeur)
          user_demandeur = User.objects.filter(id__in=id_demandeur)
          context['pending_sender'] = self.get_users_with_mutuals(user_demandeur, mes_amis_ids)
          context['pending_receiver'] = Friendship.objects.filter(receiver=user,status='pending').select_related('requester')
          context['sent_request_ids'] = id_demandeur
          # 5 suggestion
          if tab == 'suggestion':
              excluded_ids = list(set(id_demandeur + [user.id] + mes_amis_ids))
              suggestion_qs = User.objects.exclude(id__in = excluded_ids)
              context['user_to_add'] = self.get_users_with_mutuals(suggestion_qs, mes_amis_ids).order_by('-mutual_count')[:10]
          return context
"""
class SendFriendRequestView(LoginRequiredMixin, View):
        def post(self, request, pk):
            receiver = get_object_or_404(User, pk=pk)
            if receiver == request.user:
                return JsonResponse({'error':"Tu ne peux pas t'ajouter toi-meme"},status=400)
            friendship, created = Friendship.objects.get_or_create(
                requester=request.user,
                receiver=receiver,
                defaults={'status':'pending'}
            )
            if created:
                Notification.objects.create(
                    recipient=receiver,
                    sender=request.user,
                    type='friend_request',
                    message=f'{request.user.username} t\'a envoyé une demande d\'ami',
                    link=reverse_lazy('friends:friends_list'),
                )
                return JsonResponse({'status': 'ok',
                                     'message': "Demande envoyée"})
            else:
                return JsonResponse({'status': 'exists',
                                 'message':"Demande déja envoyée"})

class AcceptFriendRequestView(LoginRequiredMixin,View):
    def post(self,request, pk):
        friendship = get_object_or_404(Friendship, id=pk, receiver=request.user, status ='pending')
        friendship.status = 'accepted'
        friendship.save()
        Notification.objects.create(recipient = friendship.requester,
                                    sender=request.user,
                                    type='friend_accepted',
                                    message=f" {request.user.username} a accepté votre demande",
                                    link =f"/profile/{request.user.username}/")
        messages.success(request,f" vous etes maintenant ami avec {friendship.requester.username}")
        return JsonResponse({'status': 'ok'})
class RejectFriendRequestView(LoginRequiredMixin, View):
    def post(self,request,pk):
        print("post recu", request.method)
        friendship = Friendship.objects.filter( pk=pk, receiver = request.user, status ="pending").first()
        if friendship:
            friendship.delete()
            return JsonResponse({'status': 'ok', 'message': 'Demande Rejetée'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Demande introuvable ou deja traitée'}, status=404)

class SendMessageView(LoginRequiredMixin, View):
    def post(self, request, user_id):
        receiver = get_object_or_404(User, id=user_id)
        contenu = request.POST.get("contenu")

        if not contenu:
           messages.error(request, "Message vide")
           return redirect('friends:conversation', user_id=user_id)
        conversation=Conversation.objects.filter(participants=request.user).filter(participants=receiver).first()
        if not conversation:

           conversation = Conversation.objects.create()
           conversation.participants.add(request.user, receiver)
        Message.objects.create(conversation=conversation,
                               sender=request.user,
                               contenu=contenu)
        Notification.objects.create(recipient=receiver,
                                    sender=request.user,
                                    type='new_message',
                                    message=f"Nouveau message de {request.user.username}",
                                    link=reverse_lazy('conversation', kwargs={'user_id':request.user_id}))
        messages.success(request, "Message envoyé")
        return redirect('conversation')

class RemoveFriendView(LoginRequiredMixin, View):
    def post(self,request, user_id):
        other_user = get_object_or_404(User, id = user_id)
        Friendship.objects.filter(
            Q(requester= request.user, receiver = other_user)|
            Q(requester=other_user, receiver=request.user),
            status='accepted'
        ).delete()
        messages.info(request, f"vous n'etes plus ami avec {other_user.username}")
        return redirect('friends_list')

class NotificationListView(LoginRequiredMixin,ListView):
    model = Notification
    template_name = 'messages/notifications.html'
    context_object_name = 'notifications'

    def get_queryset(self):
        return self.request.user.notifications.all()[:20]

    def get(self,request,*args, **kwargs):
        self.request.user.notifications.filter(is_read=False).update(is_read=True)
        return super().get(request, *args,**kwargs)

class InboxView(LoginRequiredMixin, ListView):
    def get(self, request):
        conversation = Conversation.objects.filter(participants=request.user).annotate(last_msg_time=Max('messages__created_at')).order_by('-last_msg_time')
        conversation_data =[]
        seen_users = set()
        for conv in conversation:
            other_user = conv.participants.exclude(id=request.user.id).first()
            if other_user and other_user.id not in seen_users:
                seen_users.add(other_user.id)
                conversation_data.append({'other_user':other_user,'last_message':conv.messages.order_by('-created_at').first(),'conversation':conv})


        return render(request, 'messages/inbox.html',{'conversation_data': conversation_data})

    def get_queryset(self):
        return self.request.user.conversation.all().prefetch_related('participants','messages')

class ConversationView(LoginRequiredMixin,View):
   def get(self, request,user_id):
       other_user = get_object_or_404(User, id = user_id)
       if other_user == request.user:
           raise Http404("Tu ne peux pas te parler toi meme")
       conversation = get_or_create_conversation(request.user, other_user)
       if conversation is None:
           raise Http404("Vous devez etre amis pour discuter")
       messages = conversation.messages.select_related('sender').order_by('created_at')

       conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

       return render(request, 'messages/conversation.html', {'conversation': conversation,
                                                             'other_user': other_user,
                                                             'message_list': messages,
                                                              'conversation':conversation,
                                                              'user': request.user})
   def post(self, request, user_id):
       other_user= get_object_or_404(User, id=user_id)
       conversation = get_or_create_conversation(request.user, other_user)
       if conversation is None:
           raise Http404('Vous devez etre amis pour discuter')

       content= request.POST.get('content','').strip()
       if content:
           Message.objects.create(conversation=conversation, sender= request.user, content=content)
           conversation.save()

       Notification.objects.create(
               recipient=other_user,
               sender=request.user,
               type='new_message',
               message=f"Nouveau message de {request.user.username}")

       return redirect('friends:conversation',user_id=other_user.id)

class ListeAmisView(LoginRequiredMixin, View):
    def get(self, request):
        amis = Friendship.get_friends(request.user)

        return render(request,'messages/liste_amis.html',{'amis':amis})



@login_required
@require_POST
def cancel_ask(request, pk):
    demande = get_object_or_404(Friendship, requester = request.user,pk=pk, status = Friendship.PENDING)
    demande.delete()
    messages.success(request, "Demande annuler")
    return redirect('friends:friends_list')

from.profile_form import ProfileForm
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = ProfileUser
    form_class = ProfileForm
    template_name = 'messages/my_profile.html'
    success_url = reverse_lazy('friends:my_profile')
    def get_object(self, queryset=None):
        # Je recupère le profile de user connecté
        return self.request.user.profile_user
    def form_valid(self, form):
        user = self.request.user
        user.first_name = form.cleaned_data['first_name']
        user.last_name = form.cleaned_data['last_name']
        user.save()
        return super().form_valid(form)
    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['user_posts'] = BlogPost.objects.filter(author=self.request.user).order_by('-date', '-last_updated')

        return context

    def post(self, request, *args, **kwargs):

        if "like-btn" in request.POST or "comment-btn" in request.POST :
            post_id = request.POST.get("post_id")
            post_obj = get_object_or_404(BlogPost, id=post_id)
            if "like-btn" in request.POST:
                if request.user in post_obj.likes.all():
                    post_obj.likes.remove(request.user)
                else:
                    post_obj.likes.add(request.user)

            elif "comment-btn" in request.POST:
                content = request.POST.get("content")
                if content:
                    Commentaire.objects.create(
                        post=post_obj,
                        user=request.user,
                        content=content
                    )
            return redirect('friends:my_profile')
        return super().post(request, *args, **kwargs)

class UserProfileDetailView(LoginRequiredMixin, DetailView):
    model = ProfileUser
    template_name = 'messages/user_profile_detail.html'
    context_object_name = 'profile_user'
    def get_object(self, queryset = None):
        username =self.kwargs.get("username")
        return get_object_or_404(ProfileUser, user__username = username)


    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        target_user = self.object.user
        current_user = self.request.user
     # status de la relation d'amitié
        is_friend = False
        request_sent = False
        request_received = False
        if current_user.is_authenticated and current_user!=target_user:
            # 1 On verifie sils sont amis
            is_friend = Friendship.objects.filter(requester=current_user,
                                                  receiver=target_user).exists()or Friendship.objects.filter(requester=target_user,
                                                                                                          receiver=current_user).exists()
            # 2 On virifie si une demande est en attente
            if not is_friend:
                request_sent = Friendship.objects.filter(requester=current_user,receiver=target_user).exists()
                request_received = Friendship.objects.filter(requester=target_user,receiver=current_user).exists()
            context['is_friend'] = is_friend
            context['sent_request'] = request_sent
            context['received_request'] = request_received

            # les posts de user
            context['user_posts'] = BlogPost.objects.filter(author=target_user,visibilite__in=['PUBLIC','AMIS']).filter(published=True).order_by('-date')
            return context

    def post(self, request, *args, **kwargs):

        if "like-btn" in request.POST or "comment-btn" in request.POST :
            post_id = request.POST.get("post_id")
            post_obj = get_object_or_404(BlogPost, id=post_id)
            if "like-btn" in request.POST:
                if request.user in post_obj.likes.all():
                    post_obj.likes.remove(request.user)
                else:
                    post_obj.likes.add(request.user)

            elif "comment-btn" in request.POST:
                content = request.POST.get("content")
                if content:
                    Commentaire.objects.create(
                        post=post_obj,
                        user=request.user,
                        content=content
                    )
            username = kwargs.get('username') or self.kwargs.get('username')
            return redirect('friends:user_profile', username = username)
        super().post(request, *args, **kwargs)


