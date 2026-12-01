from email.mime import image
from http.client import HTTPResponse
from multiprocessing import context

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.contrib.messages.context_processors import messages
from django.db.models import Model, Q
from friends.models import ProfileUser
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView
from app.form import BlogPostForm
from app.forms_inscrire import SignUpForm
from app.models import BlogPost, Commentaire
from friends.models import Friendship


@login_required
def Profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts= BlogPost.objects.filter(author=profile_user).order_by('-date')

    friendship_status = None
    if request.user != profile_user:
        try:
            friendship = Friendship.objects.get(Q(requester=request.user, receiver=profile_user)|
                                                Q(requester=profile_user, receiver=request.user))
            friendship_status=friendship.status
        except Friendship.DoesNotExist:
            friendship_status= None

    else:
        friendship_status ='self'
    context={
        'profile_user': profile_user,
        'posts': posts,
        'friendship_status': friendship_status
    }
    return render(request,'blog/profile.html', context)


class BlogHome(ListView):
    model = BlogPost
    context_object_name = "posts"
    template_name = "blog/list.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return BlogPost.objects.filter(visibilite='PUBLIC')
        amis = Friendship.get_friends(user)
        return BlogPost.objects.filter(Q(visibilite="PUBLIC")|Q(author=user)|Q(visibilite="AMIS", author__in=amis)).filter(published=True)


@method_decorator(login_required, name="dispatch")
class BlogPostCreate(CreateView):
    model = BlogPost
    form_class = BlogPostForm
    template_name = "blog/create.html"
    success_url = reverse_lazy("app:home")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class BlogPostUpdate(LoginRequiredMixin,UserPassesTestMixin,UpdateView):
    model = BlogPost
    template_name = "blog/edit.html"
    fields = ['title', 'content', 'published', 'image']
    success_url = reverse_lazy("app:home")
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

    def handle_no_permission(self):
        post= self.get_object()
        messages.error(self.request,f"Tu ne peux pas modifier le poste de {post.author.usernamre}")
        return redirect("app:home")


class BlogPostDetail(DetailView):
    model = BlogPost
    template_name = "blog/detail.html"
    context_object_name = "post"

    def test_func(self):
        post = self.get_object()
        user = self.request.user

        if post.visibilite == "PUBLIC":
            return True
        if post.visibilite == "PRIVE":
            return post.author == user
        if post.visibilite == "AMIS":
            return post.visibilite == user or user in post.author.amis.all()
        return False

    def handle_no_permission(self):
        messages.error(self.request,"Tu n'a pas accès a ce poste")
        return redirect("app:home")

    def post(self, request, *args, **kwargs):
        post = self.get_object()
        if "like-btn" in request.POST:
            if request.user in post.likes.all():
                post.likes.remove(request.user)
            else:
                post.likes.add(request.user)

        elif "comment-btn" in request.POST:
            content = request.POST.get("content")
            if content:
                Commentaire.objects.create(
                    post=post,
                    user=request.user,
                    content=content
                )
        return redirect('app:detail', slug=post.slug)


class BlogPostDelete(LoginRequiredMixin,UserPassesTestMixin,DeleteView):
    model = BlogPost
    context_object_name = "posts"
    template_name = "blog/delete.html"
    success_url = reverse_lazy("app:home")

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

    def handle_no_permission(self):
        post = self.get_object()
        messages.error(self.request, f" Tu ne peut pas supprimer le post de {post.author.username}")
        return redirect("app:home")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Poste supprimer avec succès")
        return super().delete(request, *args, **kwargs)
# Create your views here.
def accueil(request):
    return render(request, 'blog/accueil.html')
def my_profile(request):
    return render(request, 'fiends/friends_list.html')

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'blog/signup.html'
    success_url = reverse_lazy('app:home')

    def form_invalid(self, form):

        return super().form_invalid(form)

    def form_valid(self, form):
        response = super().form_valid(form)
        ProfileUser.objects.get_or_create(user=self.request.user)
        login(self.request, self.object)
        return response




