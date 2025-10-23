from django.contrib import admin
from myblog.models import *

# Register your models here.
admin.site.register(CategoryModel)
admin.site.register(PostModel)
admin.site.register(CommentModel)
