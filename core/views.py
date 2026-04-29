from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import UserProfile, Post, Comment, Like, Follow
from .forms import RegisterForm, UserProfileForm, UserUpdateForm, PostForm, CommentForm
from django.contrib.auth.forms import AuthenticationForm


# ─── Auth Views ──────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Auto-create profile
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome to SocialSphere, {user.username}!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Home / Feed ──────────────────────────────────────────────────────────────

@login_required
def home_view(request):
    # Get IDs of users this person follows
    following_ids = Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)

    # Feed: posts from followed users + own posts
    posts = Post.objects.filter(
        Q(author__in=following_ids) | Q(author=request.user)
    ).select_related('author', 'author__profile').prefetch_related('likes', 'comments')

    # Suggested users: not yet following, not self
    suggested_users = User.objects.exclude(
        id__in=following_ids
    ).exclude(id=request.user.id).select_related('profile')[:5]

    post_form = PostForm()

    if request.method == 'POST':
        post_form = PostForm(request.POST, request.FILES)
        if post_form.is_valid():
            post = post_form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Post created!')
            return redirect('home')

    context = {
        'posts': posts,
        'post_form': post_form,
        'suggested_users': suggested_users,
    }
    return render(request, 'home.html', context)


# ─── Post Detail ─────────────────────────────────────────────────────────────

@login_required
def post_detail_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.select_related('author', 'author__profile').all()
    comment_form = CommentForm()

    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added!')
            return redirect('post_detail', post_id=post.id)

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'post_detail.html', context)


@login_required
def delete_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
    return redirect('home')


# ─── Like (AJAX) ─────────────────────────────────────────────────────────────

@login_required
def like_post_view(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()
            liked = False
        else:
            liked = True
        return JsonResponse({
            'liked': liked,
            'likes_count': post.get_likes_count()
        })
    return JsonResponse({'error': 'Invalid method'}, status=405)


# ─── Profile ─────────────────────────────────────────────────────────────────

@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, created = UserProfile.objects.get_or_create(user=profile_user)
    posts = Post.objects.filter(author=profile_user).select_related('author', 'author__profile')

    is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    followers_count = profile.get_followers_count()
    following_count = profile.get_following_count()

    context = {
        'profile_user': profile_user,
        'profile': profile,
        'posts': posts,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_own_profile': request.user == profile_user,
    }
    return render(request, 'profile.html', context)


@login_required
def edit_profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile', username=request.user.username)
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)

    context = {'user_form': user_form, 'profile_form': profile_form}
    return render(request, 'edit_profile.html', context)


# ─── Follow (AJAX) ───────────────────────────────────────────────────────────

@login_required
def follow_user_view(request, username):
    if request.method == 'POST':
        target_user = get_object_or_404(User, username=username)
        if target_user == request.user:
            return JsonResponse({'error': "You can't follow yourself"}, status=400)

        follow, created = Follow.objects.get_or_create(follower=request.user, following=target_user)
        if not created:
            follow.delete()
            following = False
        else:
            following = True

        return JsonResponse({
            'following': following,
            'followers_count': Follow.objects.filter(following=target_user).count()
        })
    return JsonResponse({'error': 'Invalid method'}, status=405)


# ─── Search ───────────────────────────────────────────────────────────────────

@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    users = []
    posts = []
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).select_related('profile').exclude(id=request.user.id)[:10]

        posts = Post.objects.filter(
            content__icontains=query
        ).select_related('author', 'author__profile')[:10]

    context = {'query': query, 'users': users, 'posts': posts}
    return render(request, 'search.html', context)
