from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from app.views import BlogHome, BlogPostCreate, BlogPostUpdate, BlogPostDetail, BlogPostDelete, accueil, SignUpView, \
    my_profile
from.import views
app_name = "app"

urlpatterns = [
    path('', accueil, name ="accueil"),
    path('signup',SignUpView.as_view(), name="signup"),
    path('login',LoginView.as_view(template_name="blog/login.html"), name = "login"),
    path('logout',LogoutView.as_view(), name="logout"),

    path('blog', BlogHome.as_view(), name ="home"),
    path('created/', BlogPostCreate.as_view(), name ="create"),
    path('edit/<str:slug>', BlogPostUpdate.as_view(), name ="edit"),
    path('profile/<str:username>', views.Profile_view, name="profile"),
    path('my_profile/<str:username>', my_profile, name="my_profile"),
    path('delete/<str:slug>', BlogPostDelete.as_view(), name="delete"),
    path('<str:slug>/', BlogPostDetail.as_view(), name ="detail"),
]