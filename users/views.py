from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from posts.models import Post
from challenges.models import ChallengeSettings, GuessAttempt
from .models import Profile

def register(request):
    from django.contrib.auth.forms import UserCreationForm
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Аккаунт {username} создан! Теперь войдите.')
            return redirect('login')
    else:
        from django.contrib.auth.forms import UserCreationForm
        form = UserCreationForm()
    return render(request, 'core/register.html', {'form': form})

@login_required
def home(request):
    user = request.user
    profile = user.profile
    
    friends_ids = profile.friends.values_list('id', flat=True)
    posts = Post.objects.filter(
        Q(author__in=friends_ids) | Q(author=user)
    ).annotate(like_count=Count('likes')).order_by('-like_count', '-created_at')
    
    return render(request, 'core/home.html', {'posts': posts, 'profile': profile})

@login_required
def search(request):
    query = request.GET.get('q', '')
    users = []
    posts = []
    
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | 
            Q(profile__interests__icontains=query) |
            Q(profile__bio__icontains=query)
        ).distinct()
        posts = Post.objects.filter(content__icontains=f'#{query}')
    
    return render(request, 'core/search.html', {'query': query, 'users': users, 'posts': posts})

@login_required
def profile_view(request, username):
    target_user = get_object_or_404(User, username=username)
    target_profile = target_user.profile
    posts = Post.objects.filter(author=target_user).order_by('-created_at')
    
    is_friend = False
    if request.user != target_user and target_profile in request.user.profile.friends.all():
        is_friend = True
    
    return render(request, 'core/profile.html', {
        'target_user': target_user,
        'target_profile': target_profile,
        'posts': posts,
        'is_friend': is_friend,
    })

@login_required
def add_friend(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if request.user != target_user:
        request.user.profile.friends.add(target_user.profile)
        messages.success(request, f'Вы добавили {target_user.username} в друзья!')
    return redirect('profile', username=target_user.username)

@login_required
def remove_friend(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    request.user.profile.friends.remove(target_user.profile)
    messages.warning(request, f'Вы удалили {target_user.username} из друзей.')
    return redirect('profile', username=target_user.username)

@login_required
def challenge_game(request):
    secret = ChallengeSettings.get_secret()
    attempts = GuessAttempt.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    if request.method == 'POST':
        try:
            guess = int(request.POST.get('number', 0))
            is_correct = (guess == secret)
            GuessAttempt.objects.create(user=request.user, guessed_number=guess, is_correct=is_correct)
            
            if is_correct:
                request.user.profile.premium_badge = True
                request.user.profile.save()
                messages.success(request, '🎉 ПОЗДРАВЛЯЮ! Ты получил ПРЕМИУМ-БЕЙДЖ!')
                return redirect('home')
            else:
                messages.error(request, f'❌ Неверно! Загадано число от 1 до 100.')
        except ValueError:
            messages.error(request, 'Введи число!')
    
    return render(request, 'core/challenge.html', {'attempts': attempts})

@login_required
def edit_profile(request):
    profile = request.user.profile
    
    if request.method == 'POST':
        age = request.POST.get('age')
        interests = request.POST.get('interests')
        bio = request.POST.get('bio')
        avatar = request.FILES.get('avatar')
        
        if age:
            profile.age = age
        if interests:
            profile.interests = interests
        if bio:
            profile.bio = bio
        if avatar:
            profile.avatar = avatar
        
        profile.save()
        messages.success(request, '✅ Профиль успешно обновлен!')
        return redirect('profile', username=request.user.username)
    
    return render(request, 'core/edit_profile.html', {'profile': profile})