from django.db import models
from datetime import datetime
from django.contrib.auth.models import User

# Create your models here.
class CategoryModel(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    class Meta():
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

class PostModel(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='image')
    category = models.ForeignKey(CategoryModel,on_delete=models.CASCADE)
    creator = models.ForeignKey(User,on_delete=models.CASCADE,null=True,blank=True)
    is_active = models.BooleanField(default=True)
    view_count = models.BigIntegerField(default=0)
    reaction = models.ManyToManyField(User,related_name='reactions')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta():
        verbose_name = 'Post'
        verbose_name_plural = 'Posts'

class CommentModel(models.Model):
    post = models.ForeignKey(PostModel,on_delete=models.CASCADE)
    author = models.ForeignKey(User,on_delete=models.CASCADE)
    message =models.TextField()
    view_count = models.BigIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.author.username} write a comment in {self.post.title}"

