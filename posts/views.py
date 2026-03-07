from django.shortcuts import render


from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.generics import ListAPIView
from django.db.models import Q

from .models import Post, Like, Favorite, RecentlyViewed,Comment
from .serializers import (PostSerializer,PostListSerializer,LikeSerializer,FavoriteSerializer,RecentlyViewedSerializer,CommentSerializer)


class PostListCreateView(APIView):

    def get_permissions(self):

        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request):
        posts = Post.objects.filter(is_deleted=False)
        search = request.query_params.get('search')

        if search:
            posts = posts.filter(
                Q(title__icontains=search) |
                Q(content__icontains=search)
            )

        author = request.query_params.get('author')
        if author:
            posts = posts.filter(author__username=author)

        ordering = request.query_params.get('ordering', '-created_at')
        if ordering in ['created_at', '-created_at']:
            posts = posts.order_by(ordering)

        serializer = PostListSerializer(posts, many=True)
        return Response({
            'status': status.HTTP_200_OK,
            'count': posts.count(),
            'posts': serializer.data
        }, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = PostSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({
            'status': status.HTTP_201_CREATED,
            'message': "Post muvaffaqiyatli yaratildi!",
            'post': serializer.data
        }, status=status.HTTP_201_CREATED)


class PostDetailView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_object(self, pk):

        try:
            return Post.objects.get(pk=pk, is_deleted=False)
        except Post.DoesNotExist:
            return None

    def get(self, request, pk):
        post = self.get_object(pk)

        if not post:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Post topilmadi!"
            }, status=status.HTTP_404_NOT_FOUND)

        post.view_count += 1
        post.save()

        if request.user.is_authenticated:
            viewed, created = RecentlyViewed.objects.get_or_create(user=request.user,post=post)
            if not created:
                viewed.save()

            recently_viewed = RecentlyViewed.objects.filter(
                user=request.user
            )
            if recently_viewed.count() > 10:
                recently_viewed.order_by('viewed_at').first().delete()

        serializer = PostSerializer(post, context={'request': request})

        return Response({
            'status': status.HTTP_200_OK,
            'post': serializer.data
        }, status=status.HTTP_200_OK)

    def put(self, request, pk):
        post = self.get_object(pk)

        if not post:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Post topilmadi!"
            }, status=status.HTTP_404_NOT_FOUND)

        if post.author != request.user:
            return Response({
                'status': status.HTTP_403_FORBIDDEN,
                'message': "Siz faqat o'z postingizni tahrirlashingiz mumkin!"
            }, status=status.HTTP_403_FORBIDDEN)

        serializer = PostSerializer( post, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Post muvaffaqiyatli yangilandi!",
            'post': serializer.data
        }, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        post = self.get_object(pk)

        if not post:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Post topilmadi!"
            }, status=status.HTTP_404_NOT_FOUND)

        if post.author != request.user:
            return Response({
                'status': status.HTTP_403_FORBIDDEN,
                'message': "Siz faqat o'z postingizni o'chirishingiz mumkin!"
            }, status=status.HTTP_403_FORBIDDEN)

        post.is_deleted = True
        post.save()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Post o'chirildi!"
        }, status=status.HTTP_200_OK)



class LikeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk, is_deleted=False)
        except Post.DoesNotExist:
            return Response({
                'message': "Post topilmadi!"
            }, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['post'] = pk

        serializer = LikeSerializer( data=data,context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Muvaffaqiyatli!",
            'like_count': post.likes.filter(vote='like').count(),
            'dislike_count': post.likes.filter(vote='dislike').count()
        }, status=status.HTTP_200_OK)



class FavoriteView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        favorites = Favorite.objects.filter(user=request.user)
        serializer = FavoriteSerializer(favorites, many=True)
        return Response({
            'status': status.HTTP_200_OK,
            'favorites': serializer.data
        })

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk, is_deleted=False)
        except Post.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Post topilmadi"
            }, status=status.HTTP_404_NOT_FOUND)

        favorite, created = Favorite.objects.get_or_create(user=request.user,post=post)
        if not created:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': "Bu post allaqachon sevimlilaringizda"
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'status': status.HTTP_201_CREATED,
            'message': "Sevimlilariga qo'shildi"
        }, status=status.HTTP_201_CREATED)

    def delete(self, request, pk):
        try:
            favorite = Favorite.objects.get(user=request.user, post_id=pk)
            favorite.delete()
            return Response({
                'status': status.HTTP_200_OK,
                'message': "Sevimlilardan olib tashlandi"
            })
        except Favorite.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Bu post sevimlilaringizda yo'q"
            }, status=status.HTTP_404_NOT_FOUND)


class RecentlyViewedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        recently_viewed = RecentlyViewed.objects.filter(user=request.user).order_by('-viewed_at')[:10]

        serializer = RecentlyViewedSerializer(recently_viewed, many=True)

        return Response({
            'status': status.HTTP_200_OK,
            'recently_viewed': serializer.data
        }, status=status.HTTP_200_OK)





class CommentView(APIView):

    def get_permissions(self):

        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request, pk):
        comments = Comment.objects.filter(post_id=pk)
        serializer = CommentSerializer(comments, many=True)

        return Response({
            'status': status.HTTP_200_OK,
            'count': comments.count(),
            'comments': serializer.data
        }, status=status.HTTP_200_OK)

    def post(self, request, pk):
        try:
            post = Post.objects.get(pk=pk, is_deleted=False)
        except Post.DoesNotExist:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Post topilmadi!"
            }, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['post'] = pk

        serializer = CommentSerializer(data=data,context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'status': status.HTTP_201_CREATED,
            'message': "Komment qo'shildi!",
            'comment': serializer.data
        }, status=status.HTTP_201_CREATED)



class CommentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return Comment.objects.get(pk=pk)
        except Comment.DoesNotExist:
            return None

    def put(self, request, pk):
        comment = self.get_object(pk)

        if not comment:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Komment topilmadi"
            }, status=status.HTTP_404_NOT_FOUND)

        if comment.author != request.user:
            return Response({
                'status': status.HTTP_403_FORBIDDEN,
                'message': "Siz faqat o'z kommentingizni tahrirlashingiz mumkin"
            }, status=status.HTTP_403_FORBIDDEN)

        serializer = CommentSerializer(comment, data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Komment yangilandi",
            'comment': serializer.data
        }, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        comment = self.get_object(pk)

        if not comment:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': "Komment topilmadi"
            }, status=status.HTTP_404_NOT_FOUND)

        if comment.author != request.user:
            return Response({
                'status': status.HTTP_403_FORBIDDEN,
                'message': "siz faqat o'z kommentingizni o'chirishingiz mumkin!"
            }, status=status.HTTP_403_FORBIDDEN)

        comment.delete()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Komment o'chirildi"
        }, status=status.HTTP_200_OK)


