from django import template
from core.models import Follow

register = template.Library()


@register.filter
def is_following(user, target_user):
    """Check if user is following target_user."""
    if not user.is_authenticated:
        return False
    return Follow.objects.filter(follower=user, following=target_user).exists()


@register.filter
def liked_by(post, user):
    """Check if post is liked by user."""
    if not user.is_authenticated:
        return False
    return post.is_liked_by(user)
