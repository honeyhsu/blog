from django.shortcuts import render, redirect 
from myblog.models import *
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator

# Create your views here.

def Index(request):
    posts = PostModel.objects.filter(is_active=True).order_by('-created_at') 
    paginator = Paginator(posts, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)    
    return render(request,'index.html',{"posts":page_obj})

@login_required(login_url='/login/')
@permission_required('myblog.view_categorymodel',login_url='/login/')
def CategoryCreate(request):
    if request.method == 'GET':
        return render(request,'category_create.html')
    if request.method == 'POST':
        category = CategoryModel.objects.create(
            name = request.POST.get('name'),
            description = request.POST.get('description'),
        )
        category.save()
        return redirect('category_list')
    
@login_required(login_url='/login/')
@permission_required('myblog.view_categorymodel',login_url='/login/')
def CategoryList(request):
    categories = CategoryModel.objects.all().order_by('-created_at')
    return render(request,'category_list.html',{"categories":categories}) 

def Search(request):
    query = request.GET.get("query")
    if query:
        posts = PostModel.objects.filter(
            Q(title__icontains = query) |
            Q(description__icontains = query) |
            Q(category__name__icontains = query)
        ).order_by('-created_at') 
    else:
        posts = PostModel.objects.all().order_by('-created_at') 
    return render(request,'index.html',{'query':query,'posts':posts})

@login_required(login_url='/login/')    
def CategoryUpdate(request,pk):
    category = CategoryModel.objects.get(id=pk)
    if request.method == 'GET':
        return render(request,'category_update.html',{"category":category})
    if request.method == 'POST':
        category.name = request.POST.get('name')
        category.description = request.POST.get('description')
        category.save()
        return redirect('category_list')

def CategoryDelete(request,pk):   
    category = CategoryModel.objects.get(id=pk)
    if request.method == 'GET':
        return render(request,'category_delete.html',{"category":category})
    if request.method == 'POST':
        category.delete()        
        return redirect('category_list')
    
@login_required(login_url='/login/')    
def PostList(request): 
    posts = PostModel.objects.all().order_by('-created_at')   
    return render(request,'post_list.html',{"posts":posts})    
    
@login_required(login_url='/login/')
def PostCreate(request,page):
    categories = CategoryModel.objects.all()
    users = User.objects.filter(is_superuser = False)
    if request.method == 'GET':
        return render(request,'post_create.html',{"categories":categories,"page":page})
    if request.method == 'POST':
        post = PostModel.objects.create(
            title = request.POST.get('title'),
            description = request.POST.get('description'),
            image = request.FILES.get('image'),
            category_id = request.POST.get('category'),
            creator_id = request.user.id,
        )
        post.save()
        subject = 'New Post For You'
        message = f'Post title is {post.title}, Decription is {post.description}'
        email_from = settings.EMAIL_HOST_USER
        recipient_list = [user.email for user in users if user.email]
        send_mail( subject,message,email_from,recipient_list)
        if page == "home":
            return redirect('/')
        else:
            return redirect('/post/list/')

@login_required(login_url='/login/')
def PostUpdate(request,pk,page):
    categories = CategoryModel.objects.all()
    post = PostModel.objects.get(id=pk)
    if request.method == 'GET':
        return render(request,'post_update.html',{"post":post,"categories":categories,"page":page})
    if request.method == 'POST':
        post.title = request.POST.get('title')
        post.description = request.POST.get('description')   
        
        if request.FILES.get('image'):
            post.image.delete()
            post.image = request.FILES.get('image')
            
        post.category_id = request.POST.get('category')
        post.creator_id = request.user.id
        post.save()
        if page == "home":
            return redirect('/')
        else:
            return redirect('/post/list/')
        
@login_required(login_url='/login/')
def PostDelete(request,pk,page):
    post = PostModel.objects.get(id=pk)
    if request.method == 'GET':
        return render(request,'post_delete.html',{"post":post,"page":page})
    if request.method == 'POST':
        if post.image:
            post.image.delete()
        post.delete()
        if page == "home":
            return redirect('/')
        else:        
            return redirect('/post/list/')
        
def PostDetails(request,pk):  
    post = PostModel.objects.get(id=pk)
    post.view_count +=1
    post.save()  
    comments = CommentModel.objects.filter(post_id=post.id).order_by('-created_at')   
    
    if request.method == 'GET': 
        return render(request,'post_details.html',{"post":post,"comments":comments})    
          
    
def Login(request):
    if request.method == 'GET':
        return render(request,'login.html')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request,"Please fill in all fields")
            return redirect('/login/')

        user = authenticate(username=username,password=password)

        # if user is not None:
        if user:
            login(request,user)
            messages.success(request,"Login successfully")
            return redirect('/')
        else:
            messages.error(request,"Username or password is incorrect")
            return redirect('/login/')
        
def Logout(request):
    logout(request)
    return redirect('/login/')

def Register(request):
    if request.method == 'GET':
        return render(request,'register.html')
    if request.method == 'POST':
        username = request.POST.get('username')
        email= request.POST.get('email')
        password= request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not email or not password or not confirm_password:
            messages.error(request,"Please fill in all fields")
            return redirect('/register/')
        
        if User.objects.filter(username=username).exists():
            messages.error(request,"Username already exists")
            return redirect('/register/')

        if password  != confirm_password:
            messages.error(request,"Password does not match")
            return redirect('/register/')
        
        user = User.objects.create_user(
            username = username,
            email= email,
            password= password,           
        )           
       
        user.save()
        login(request,user)
        messages.success(request,"Register successfully")
        return redirect('/') 
       
def CommentCreate(request,post_pk):
    post = PostModel.objects.get(id=post_pk)
    if request.method == 'POST':
        comment = CommentModel.objects.create(
            post_id = post.id,
            author_id = request.user.id,
            message = request.POST.get('message'),
        )
        comment.save()
        messages.success(request,"Comment successfully")
        return redirect(f'/post/details/{post.id}/#comment_box')

def CommentUpdate(request,pk):
    comment = CommentModel.objects.get(id=pk)
    if request.method == 'GET':
        return render(request,"comment_update.html",{"comment":comment})
    if request.method == 'POST': 
        comment.message = request.POST.get('message')
        comment.save()
        messages.success(request,"Updated Successfully")
        return redirect(f"/post/details/{comment.post.id}/#single_comment_{comment.id}")
    
def CommentDelete(request,pk):
    comment = CommentModel.objects.get(id=pk)
    comment.delete()
    messages.success(request,"Delete Successfully")
    return redirect(f"/post/details/{comment.post.id}/#comment_box")

def ActivatePost(request, pk):
    post =PostModel.objects.get(id = pk)
    post.is_active = True
    post.save()
    messages.success(request,"Post activate successfully")
    return redirect('/post/list/')

def DeactivatePost(request, pk):
    post =PostModel.objects.get(id = pk)
    post.is_active = False
    post.save()
    messages.success(request,"Post deactivate successfully")
    return redirect('/post/list/')

def EmailConfirmation(request):
    if request.method == 'GET':
        return render(request,'email_confirmation.html')
    if request.method == 'POST':
        email =request.POST.get('email')

        if User.objects.filter(email = email).exists():
            return redirect(f'/reset_password/{email}/')
        else:
            messages.error(request,"Email not found")
            return redirect("/email_confirmation/")

def ResetPassword(request,email):
    user = User.objects.get(email = email)
    if request.method == 'GET':
        return render(request,"reset_password.html",{"user":user})
    if request.method == 'POST':
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password != confirm_password:
            messages.error(request,"Password does not match")
            return redirect(f'/reset_password/{email}')
        else:
            user.set_password(password)
            user.save()
            messages.success(request,"Password reset successfully")
            return redirect('/login/')

def ChangePassword(request):
    user = request.user
    if request.method =='GET':
        return render(request,"change_password.html",{"user":user})
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not user.check_password(current_password):
            messages.error(request,"Current password is incorrent")
            return redirect('/change_password/')
        
        elif new_password != confirm_password:
            messages.error(request,"Password does not match")
            return redirect('/change_password/')
        
        elif current_password == new_password:
            messages.error(request,"New password should not same as current password")
            return redirect('/change_password/')
        
        else:
            user.set_password(new_password)
            user.save()
            messages.success(request,"Password has been changed successfully")
            return redirect('/login/')
        
def Page404(request):
    return render(request,'page_404.html')

def ReactionToggle(request,pk):
    post = PostModel.objects.get(id=pk)

    if request.user in post.reaction.all():
        post.reaction.remove(request.user)
    else:
        post.reaction.add(request.user)
    return redirect(f'/post/details/{post.id}/')
