"""
URL configuration for blog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, re_path
from django.conf import settings
from django.conf.urls.static import static
from myblog import views

urlpatterns = [    
    path('admin/', admin.site.urls),
    path('',views.Index),
    path('category/create/',views.CategoryCreate),
    path('category/update/<int:pk>/',views.CategoryUpdate),
    path('category/delete/<int:pk>/',views.CategoryDelete),
    path('category/list/',views.CategoryList,name='category_list'),
    path('post/list/',views.PostList),
    path('post/create/<str:page>/',views.PostCreate),
    path('post/update/<int:pk>/<str:page>/',views.PostUpdate),
    path('post/delete/<int:pk>/<str:page>/',views.PostDelete), 
    path('post/activate/<int:pk>/',views.ActivatePost),
    path('post/deactivate/<int:pk>/',views.DeactivatePost),   
    path('login/',views.Login),
    path('logout/',views.Logout),
    path('post/details/<int:pk>/',views.PostDetails),
    path('register/',views.Register),
    path('comment/create/<int:post_pk>/',views.CommentCreate), 
    path('comment/update/<int:pk>/',views.CommentUpdate),
    path('comment/delete/<int:pk>/',views.CommentDelete),
    path('search/',views.Search),  
    path('email_confirmation/',views.EmailConfirmation), 
    path('reset_password/<str:email>/',views.ResetPassword),
    path('change_password/',views.ChangePassword), 
    path('reaction_toggle/<int:pk>/',views.ReactionToggle),
    re_path(r'^.*/$',views.Page404),    
]+static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)+static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
