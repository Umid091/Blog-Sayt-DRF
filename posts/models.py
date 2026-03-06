from django.db import models

from django.db import models
from users.models import CustomUser


class Post(models.Model):
    author = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='posts', verbose_name="Muallif")
    title = models.CharField(max_length=255, verbose_name="Sarlavha")
    content = models.TextField(verbose_name="Mazmun")
    image = models.ImageField(upload_to='posts/', blank=True, null=True, verbose_name="Rasm")
    view_count = models.PositiveIntegerField(default=0, verbose_name="Ko'rishlar soni")
    is_deleted = models.BooleanField(default=False, verbose_name="O'chirilganmi?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Post"
        verbose_name_plural = "Postlar"
        ordering = ['-created_at']

    def __str__(self):
        return self.title



class Like(models.Model):
    LIKE = 'like'
    DISLIKE = 'dislike'

    VOTE_CHOICES = [
        (LIKE, '👍 Like'),
        (DISLIKE, '👎 Dislike'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='likes')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    vote = models.CharField(max_length=10, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Like"
        verbose_name_plural = "Likelar"
        unique_together = ['user', 'post']

    def __str__(self):
        return f"{self.user.username} — {self.vote} — {self.post.title}"


class Favorite(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='favorites')
    post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Sevimli"
        verbose_name_plural = "Sevimlilar"
        unique_together = ['user', 'post']

    def __str__(self):
        return f"{self.user.username} — {self.post.title}"


class RecentlyViewed(models.Model):
    user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='recently_viewed')
    post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name='recently_viewed')
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Oxirgi ko'rilgan"
        verbose_name_plural = "Oxirgi ko'rilganlar"
        ordering = ['-viewed_at']
        unique_together = ['user', 'post']

    def __str__(self):
        return f"{self.user.username} — {self.post.title}"




class Comment(models.Model):
    author = models.ForeignKey(CustomUser,on_delete=models.CASCADE, related_name='comments', verbose_name="Muallif")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name="Post")
    content = models.TextField(verbose_name="Mazmun")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Komment"
        verbose_name_plural = "Kommentlar"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author.username} — {self.post.title}"
