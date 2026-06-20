from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Post, Like, Comment

@login_required
def create_post(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('image')
        video = request.FILES.get('video')
        
        if content or image or video:
            Post.objects.create(author=request.user, content=content, image=image, video=video)
            messages.success(request, 'Пост опубликован!')
            request.user.profile.karma += 1
            request.user.profile.save()
        else:
            messages.error(request, 'Пост не может быть пустым!')
    return redirect('home')

@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    
    if not created:
        like.delete()
        messages.info(request, 'Лайк убран')
    else:
        messages.success(request, 'Лайк поставлен!')
        post.author.profile.karma += 1
        post.author.profile.save()
    return redirect('home')

@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Comment.objects.create(author=request.user, post=post, content=content)
            messages.success(request, 'Комментарий добавлен!')
            post.author.profile.karma += 1
            post.author.profile.save()
    return redirect('home')

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if post.author == request.user or request.user.profile.is_admin:
        post.delete()
        messages.warning(request, 'Пост удален')
    else:
        messages.error(request, 'У вас нет прав!')
    return redirect('home')