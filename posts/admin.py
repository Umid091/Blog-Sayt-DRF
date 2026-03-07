from django.contrib import admin

from .models import *

admin.site.register([Post,Like,Favorite,RecentlyViewed,Comment])



