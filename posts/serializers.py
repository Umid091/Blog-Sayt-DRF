from rest_framework import serializers
from .models import Post, Like, Favorite, RecentlyViewed,Comment
from users.models import CustomUser



class PostSerializer(serializers.ModelSerializer):

    author = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()
    dislike_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'title', 'content', 'image',
            'view_count', 'like_count', 'dislike_count',
            'is_deleted', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'view_count', 'created_at', 'updated_at']

    def get_author(self, obj):
        return {
            'id': obj.author.id,
            'username': obj.author.username,
            'full_name': f"{obj.author.first_name} {obj.author.last_name}"
        }

    def get_like_count(self, obj):
        return obj.likes.filter(vote='like').count()

    def get_dislike_count(self, obj):
        return obj.likes.filter(vote='dislike').count()

    def create(self, validated_data):
        author = self.context['request'].user
        post = Post.objects.create(author=author, **validated_data)
        return post


class PostListSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    like_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'title', 'image',
            'view_count', 'like_count', 'created_at'
        ]

    def get_author(self, obj):
        return obj.author.username

    def get_like_count(self, obj):
        return obj.likes.filter(vote='like').count()




class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ['id', 'post', 'vote', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        user = self.context['request'].user

        like, created = Like.objects.get_or_create(
            user=user,
            post=validated_data['post'],
            defaults={'vote': validated_data['vote']}
        )

        if not created:
            like.vote = validated_data['vote']
            like.save()

        return like



class FavoriteSerializer(serializers.ModelSerializer):
    post = PostListSerializer( read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'post', 'post_id', 'created_at']

    def create(self, validated_data):
        user = self.context['request'].user

        favorite, created = Favorite.objects.get_or_create(
            user=user,
            post=validated_data['post_id']
        )

        if not created:
            raise serializers.ValidationError({
                'message': "Bu post allaqachon sevimlilaringizda!"
            })

        return favorite



class RecentlyViewedSerializer(serializers.ModelSerializer):
    post= PostListSerializer(read_only=True)

    class Meta:
        model = RecentlyViewed
        fields = ['id', 'post', 'viewed_at']
        read_only_fields = ['id', 'viewed_at']



class CommentSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'author', 'post', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']

    def get_author(self, obj):
        return {
            'id': obj.author.id,
            'username': obj.author.username,
        }

    def create(self, validated_data):
        author = self.context['request'].user
        comment = Comment.objects.create(author=author, **validated_data)
        return comment