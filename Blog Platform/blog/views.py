from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils.text import slugify
from django.core.mail import send_mail
from django.conf import settings as django_settings
from .models import (Post, Comment, Category, Tag, Profile, Like, Bookmark,
                     Newsletter, ChatMessage, Follow, Notification, EmailVerification, PostView)
from .forms import PostForm, CommentForm, ProfileForm, UserUpdateForm, RegisterForm
import json
import uuid


def get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def send_email_safe(subject, message, recipient_list, html_message=None):
    try:
        send_mail(subject=subject, message=message, from_email=django_settings.DEFAULT_FROM_EMAIL,
                  recipient_list=recipient_list, html_message=html_message, fail_silently=False)
        return True
    except Exception as e:
        print(f"[Email Error] {e}")
        return False


def create_notification(recipient, sender, notif_type, message, post=None, follow=None):
    if recipient == sender:
        return
    notif = Notification.objects.create(
        recipient=recipient, sender=sender, notification_type=notif_type,
        message=message, post=post, follow=follow)
    site_url = getattr(django_settings, 'SITE_URL', 'http://localhost:8000')
    html = f"""<div style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:20px;background:#f9fafb;border-radius:12px;">
      <h2 style="color:#6366f1;">BlogHub Notification</h2>
      <p style="font-size:16px;color:#1f2937;">{message}</p>
      <a href="{site_url}" style="display:inline-block;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:white;padding:10px 22px;border-radius:8px;text-decoration:none;margin-top:10px;">Visit BlogHub</a>
    </div>"""
    send_email_safe(subject=f"[BlogHub] {notif_type.replace('_',' ').title()}", message=message,
                    recipient_list=[recipient.email], html_message=html)
    return notif


def get_ai_response(post_content, user_question, conversation_history=None):
    try:
        from anthropic import Anthropic
        if not django_settings.ANTHROPIC_API_KEY or 'your-anthropic' in django_settings.ANTHROPIC_API_KEY:
            return "AI Chatbot not configured."
        client = Anthropic(api_key=django_settings.ANTHROPIC_API_KEY)
        msgs = list(conversation_history or [])
        context = f"You are a helpful assistant on a blog. Blog content: {post_content[:3000]}\n\nUser: {user_question}"
        msgs.append({"role": "user", "content": context})
        response = client.messages.create(model="claude-sonnet-4-20250514", max_tokens=1000, messages=msgs)
        return response.content[0].text
    except Exception as e:
        return f"AI error: {str(e)}"


def home(request):
    posts_list = Post.objects.filter(status='published').select_related('author', 'category').prefetch_related('tags')
    search_query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')
    tag_filter = request.GET.get('tag', '')
    sort_by = request.GET.get('sort', 'newest')

    if search_query:
        posts_list = posts_list.filter(
            Q(title__icontains=search_query) | Q(content__icontains=search_query) |
            Q(tags__name__icontains=search_query) | Q(author__username__icontains=search_query) |
            Q(category__name__icontains=search_query) | Q(excerpt__icontains=search_query)
        ).distinct()
    if category_filter:
        posts_list = posts_list.filter(category__slug=category_filter)
    if tag_filter:
        posts_list = posts_list.filter(tags__slug=tag_filter)

    sort_map = {'newest': '-created_at', 'oldest': 'created_at', 'most_viewed': '-views'}
    if sort_by == 'most_liked':
        posts_list = posts_list.annotate(likes_count=Count('likes')).order_by('-likes_count')
    else:
        posts_list = posts_list.order_by(sort_map.get(sort_by, '-created_at'))

    paginator = Paginator(posts_list, 9)
    posts = paginator.get_page(request.GET.get('page'))
    popular_posts = Post.objects.filter(status='published').order_by('-views')[:5]
    categories = Category.objects.annotate(post_count=Count('posts')).order_by('-post_count')[:10]
    all_tags = Tag.objects.annotate(post_count=Count('posts')).order_by('-post_count')[:20]

    context = {
        'posts': posts, 'popular_posts': popular_posts, 'categories': categories,
        'all_tags': all_tags, 'search_query': search_query, 'category_filter': category_filter,
        'tag_filter': tag_filter, 'sort_by': sort_by,
    }
    return render(request, 'blog/home.html', context)


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status='published')
    ip = get_client_ip(request)
    try:
        if request.user.is_authenticated:
            _, created = PostView.objects.get_or_create(post=post, user=request.user, defaults={'ip_address': ip})
        else:
            _, created = PostView.objects.get_or_create(post=post, ip_address=ip, user=None)
        if created:
            Post.objects.filter(pk=post.pk).update(views=post.views + 1)
            post.refresh_from_db(fields=['views'])
    except Exception:
        pass

    comments = post.comments.filter(approved=True, parent=None)
    user_liked = user_bookmarked = False
    if request.user.is_authenticated:
        user_liked = Like.objects.filter(user=request.user, post=post).exists()
        user_bookmarked = Bookmark.objects.filter(user=request.user, post=post).exists()

    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            parent_id = request.POST.get('parent_id')
            if parent_id:
                try:
                    comment.parent = Comment.objects.get(id=parent_id)
                except Comment.DoesNotExist:
                    pass
            comment.save()
            if post.author != request.user:
                create_notification(recipient=post.author, sender=request.user, notif_type='new_comment',
                                    message=f'{request.user.username} commented on your post "{post.title}"', post=post)
            messages.success(request, 'Your comment has been posted!')
            return redirect('post-detail', slug=slug)
    else:
        comment_form = CommentForm()

    related_posts = Post.objects.filter(category=post.category, status='published').exclude(id=post.id)[:3]
    unique_views = PostView.objects.filter(post=post).count()
    return render(request, 'blog/post_detail.html', {
        'post': post, 'comments': comments, 'comment_form': comment_form,
        'related_posts': related_posts, 'user_liked': user_liked,
        'user_bookmarked': user_bookmarked, 'unique_views': unique_views,
    })


@require_POST
def ai_chat(request, slug):
    post = get_object_or_404(Post, slug=slug)
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')
        session_id = data.get('session_id', str(uuid.uuid4()))
        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)
        history = []
        for msg in ChatMessage.objects.filter(post=post, session_id=session_id).order_by('created_at')[:10]:
            history.extend([{"role": "user", "content": msg.message}, {"role": "assistant", "content": msg.response}])
        ai_response = get_ai_response(post.content, user_message, history)
        cm = ChatMessage.objects.create(post=post, user=request.user if request.user.is_authenticated else None,
                                        session_id=session_id, message=user_message, response=ai_response)
        return JsonResponse({'response': ai_response, 'session_id': session_id, 'timestamp': cm.created_at.isoformat()})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        tag_input = request.POST.get('tag_input', '')
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.slug = slugify(post.title)
            orig = post.slug
            c = 1
            while Post.objects.filter(slug=post.slug).exists():
                post.slug = f"{orig}-{c}"; c += 1
            post.save()
            form.save_m2m()
            if tag_input:
                for t in [x.strip() for x in tag_input.split(',') if x.strip()]:
                    tag, _ = Tag.objects.get_or_create(slug=slugify(t), defaults={'name': t})
                    post.tags.add(tag)
            for f in Follow.objects.filter(following=request.user, status='accepted').select_related('follower'):
                create_notification(recipient=f.follower, sender=request.user, notif_type='new_post',
                                    message=f'{request.user.username} published: "{post.title}"', post=post)
            messages.success(request, 'Post created!')
            return redirect('post-detail', slug=post.slug)
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form, 'title': 'Create Post', 'all_tags': Tag.objects.all()})


@login_required
def update_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user:
        messages.error(request, 'You can only edit your own posts!')
        return redirect('post-detail', slug=slug)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        tag_input = request.POST.get('tag_input', '')
        if form.is_valid():
            post = form.save(commit=False)
            if 'title' in form.changed_data:
                post.slug = slugify(post.title)
            post.save(); form.save_m2m()
            if tag_input:
                for t in [x.strip() for x in tag_input.split(',') if x.strip()]:
                    tag, _ = Tag.objects.get_or_create(slug=slugify(t), defaults={'name': t})
                    post.tags.add(tag)
            messages.success(request, 'Post updated!')
            return redirect('post-detail', slug=post.slug)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/post_form.html', {'form': form, 'title': 'Update Post', 'all_tags': Tag.objects.all()})


@login_required
def delete_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if post.author != request.user:
        messages.error(request, 'You can only delete your own posts!'); return redirect('post-detail', slug=slug)
    if request.method == 'POST':
        post.delete(); messages.success(request, 'Post deleted!'); return redirect('home')
    return render(request, 'blog/post_confirm_delete.html', {'post': post})


def category_posts(request, slug):
    category = get_object_or_404(Category, slug=slug)
    posts = Paginator(Post.objects.filter(category=category, status='published'), 9).get_page(request.GET.get('page'))
    return render(request, 'blog/category_posts.html', {'category': category, 'posts': posts})


def tag_posts(request, slug):
    tag = get_object_or_404(Tag, slug=slug)
    posts = Paginator(Post.objects.filter(tags=tag, status='published'), 9).get_page(request.GET.get('page'))
    return render(request, 'blog/tag_posts.html', {'tag': tag, 'posts': posts})


def author_profile(request, username):
    author = get_object_or_404(User, username=username)
    posts_list = Post.objects.filter(author=author, status='published')
    posts = Paginator(posts_list, 9).get_page(request.GET.get('page'))
    is_following = False; follow_status = None
    if request.user.is_authenticated and request.user != author:
        follow = Follow.objects.filter(follower=request.user, following=author).first()
        if follow:
            is_following = True; follow_status = follow.status
    return render(request, 'blog/author_profile.html', {
        'author': author, 'posts': posts, 'total_posts': posts_list.count(),
        'total_views': sum(p.views for p in posts_list), 'is_following': is_following,
        'follow_status': follow_status,
        'followers_count': Follow.objects.filter(following=author, status='accepted').count(),
        'following_count': Follow.objects.filter(follower=author, status='accepted').count(),
    })


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Save user but mark inactive until OTP verified
            user = form.save(commit=False)
            user.is_active = False  # Block login until OTP verified
            user.save()

            # Generate OTP
            ev, _ = EmailVerification.objects.get_or_create(user=user)
            otp = ev.generate_otp()

            # Send OTP email
            html = f"""
            <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;padding:0;background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.1);">
              <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:32px 40px;text-align:center;">
                <h1 style="color:white;margin:0;font-size:28px;font-family:Georgia,serif;">✍️ BlogHub</h1>
                <p style="color:rgba(255,255,255,0.85);margin:6px 0 0;font-size:14px;">Your creative writing space</p>
              </div>
              <div style="padding:40px;">
                <h2 style="color:#1f2937;margin:0 0 8px;font-size:22px;">Welcome, <strong>{user.username}</strong>! 👋</h2>
                <p style="color:#6b7280;margin:0 0 28px;line-height:1.6;">Enter this one-time password to verify your email and access your dashboard.</p>
                <div style="background:linear-gradient(135deg,#f0f0ff,#faf0ff);border:2px dashed #6366f1;border-radius:12px;padding:24px;text-align:center;margin-bottom:28px;">
                  <p style="color:#6b7280;font-size:13px;margin:0 0 8px;letter-spacing:1px;text-transform:uppercase;">Your OTP Code</p>
                  <div style="font-size:48px;font-weight:900;letter-spacing:12px;color:#6366f1;font-family:monospace;">{otp}</div>
                  <p style="color:#9ca3af;font-size:12px;margin:8px 0 0;">⏱️ Valid for <strong>10 minutes</strong></p>
                </div>
                <p style="color:#9ca3af;font-size:12px;text-align:center;margin:0;">If you didn't create a BlogHub account, you can safely ignore this email.</p>
              </div>
              <div style="background:#f9fafb;padding:16px 40px;text-align:center;border-top:1px solid #e5e7eb;">
                <p style="color:#9ca3af;font-size:11px;margin:0;">© 2025 BlogHub · Making writing magical</p>
              </div>
            </div>
            """
            email_sent = send_email_safe(
                subject="🔐 Your BlogHub OTP - " + otp,
                message=f"Hi {user.username}, your BlogHub OTP is: {otp} (valid 10 minutes)",
                recipient_list=[user.email],
                html_message=html,
            )

            # Store user id in session to link OTP page
            request.session['pending_verify_user_id'] = user.id

            if email_sent:
                messages.success(request, f'OTP sent to {user.email}. Please check your inbox.')
            else:
                messages.warning(request, f'Account created! SMTP not configured — use OTP: {otp}')

            return redirect('verify-otp')
    else:
        form = RegisterForm()
    return render(request, 'blog/register.html', {'form': form})


def verify_otp(request):
    user_id = request.session.get('pending_verify_user_id')
    if not user_id:
        messages.error(request, 'Session expired. Please register again.')
        return redirect('register')

    try:
        user = User.objects.get(id=user_id)
        ev = user.email_verification
    except (User.DoesNotExist, EmailVerification.DoesNotExist):
        messages.error(request, 'Invalid session. Please register again.')
        return redirect('register')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'resend':
            otp = ev.generate_otp()
            html = f"""
            <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;padding:0;background:#ffffff;border-radius:16px;overflow:hidden;">
              <div style="background:linear-gradient(135deg,#6366f1,#8b5cf6);padding:32px 40px;text-align:center;">
                <h1 style="color:white;margin:0;font-size:28px;">✍️ BlogHub</h1>
              </div>
              <div style="padding:40px;">
                <h2 style="color:#1f2937;">New OTP for {user.username}</h2>
                <div style="background:linear-gradient(135deg,#f0f0ff,#faf0ff);border:2px dashed #6366f1;border-radius:12px;padding:24px;text-align:center;margin:24px 0;">
                  <p style="color:#6b7280;font-size:13px;margin:0 0 8px;letter-spacing:1px;text-transform:uppercase;">Your New OTP</p>
                  <div style="font-size:48px;font-weight:900;letter-spacing:12px;color:#6366f1;font-family:monospace;">{otp}</div>
                  <p style="color:#9ca3af;font-size:12px;margin:8px 0 0;">⏱️ Valid for 10 minutes</p>
                </div>
              </div>
            </div>
            """
            email_sent = send_email_safe(
                subject=f"🔐 New BlogHub OTP - {otp}",
                message=f"Your new OTP is: {otp}",
                recipient_list=[user.email],
                html_message=html,
            )
            if email_sent:
                messages.success(request, f'New OTP sent to {user.email}.')
            else:
                messages.warning(request, f'SMTP not configured. OTP: {otp}')
            return redirect('verify-otp')

        # Verify OTP
        entered = ''.join([
            request.POST.get('otp_1', ''),
            request.POST.get('otp_2', ''),
            request.POST.get('otp_3', ''),
            request.POST.get('otp_4', ''),
            request.POST.get('otp_5', ''),
            request.POST.get('otp_6', ''),
        ])

        if ev.is_otp_valid(entered):
            ev.is_verified = True
            ev.otp = ''
            ev.save()
            user.is_active = True
            user.save()
            del request.session['pending_verify_user_id']
            login(request, user)
            messages.success(request, f'🎉 Email verified! Welcome to BlogHub, {user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid or expired OTP. Please try again.')

    return render(request, 'blog/verify_otp.html', {
        'user': user,
        'email': user.email,
    })


def verify_email(request, token):
    """Legacy link-based verification (kept for backwards compatibility)."""
    try:
        ev = EmailVerification.objects.get(token=token)
        ev.is_verified = True
        ev.save()
        ev.user.is_active = True
        ev.user.save()
        messages.success(request, '🎉 Email verified successfully!')
    except EmailVerification.DoesNotExist:
        messages.error(request, 'Invalid or expired verification link.')
    return redirect('home')


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(username=form.cleaned_data.get('username'), password=form.cleaned_data.get('password'))
            if user:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'blog/login.html', {'form': form})


def logout_view(request):
    logout(request); messages.info(request, 'You have been logged out.'); return redirect('home')


@login_required
def profile_edit(request):
    if request.method == 'POST':
        uf = UserUpdateForm(request.POST, instance=request.user)
        pf = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if uf.is_valid() and pf.is_valid():
            uf.save(); pf.save()
            messages.success(request, 'Profile updated!')
            return redirect('author-profile', username=request.user.username)
    else:
        uf = UserUpdateForm(instance=request.user)
        pf = ProfileForm(instance=request.user.profile)
    return render(request, 'blog/profile_edit.html', {'user_form': uf, 'profile_form': pf})


@login_required
@require_POST
def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete(); liked = False
    else:
        liked = True
        if post.author != request.user:
            create_notification(recipient=post.author, sender=request.user, notif_type='post_liked',
                                message=f'{request.user.username} liked your post "{post.title}"', post=post)
    return JsonResponse({'liked': liked, 'likes_count': post.likes.count()})


@login_required
@require_POST
def bookmark_post(request, slug):
    post = get_object_or_404(Post, slug=slug)
    bm, created = Bookmark.objects.get_or_create(user=request.user, post=post)
    if not created:
        bm.delete(); return JsonResponse({'bookmarked': False, 'message': 'Bookmark removed'})
    return JsonResponse({'bookmarked': True, 'message': 'Post bookmarked!'})


@login_required
def user_bookmarks(request):
    posts = [b.post for b in Bookmark.objects.filter(user=request.user).select_related('post')]
    return render(request, 'blog/bookmarks.html', {'posts': posts})


@require_POST
def newsletter_subscribe(request):
    email = request.POST.get('email')
    if not email:
        return JsonResponse({'error': 'Email is required'}, status=400)
    _, created = Newsletter.objects.get_or_create(email=email)
    return JsonResponse({'message': 'Successfully subscribed!' if created else 'Already subscribed!'})


@login_required
@require_POST
def follow_user(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow == request.user:
        return JsonResponse({'error': 'Cannot follow yourself'}, status=400)
    existing = Follow.objects.filter(follower=request.user, following=user_to_follow).first()
    if existing:
        Notification.objects.filter(recipient=user_to_follow, sender=request.user, notification_type='follow_request').delete()
        existing.delete()
        return JsonResponse({'status': 'unfollowed', 'message': f'Unfollowed {user_to_follow.username}'})
    follow = Follow.objects.create(follower=request.user, following=user_to_follow, status='pending')
    create_notification(recipient=user_to_follow, sender=request.user, notif_type='follow_request',
                        follow=follow, message=f'{request.user.username} sent you a follow request')
    return JsonResponse({'status': 'requested', 'message': f'Follow request sent to {user_to_follow.username}'})


@login_required
def follow_requests(request):
    pending = Follow.objects.filter(following=request.user, status='pending').select_related('follower')
    return render(request, 'blog/follow_requests.html', {'pending_requests': pending})


@login_required
@require_POST
def accept_follow(request, follow_id):
    follow = get_object_or_404(Follow, id=follow_id, following=request.user, status='pending')
    follow.status = 'accepted'; follow.save()
    Notification.objects.filter(recipient=request.user, sender=follow.follower, notification_type='follow_request').update(is_read=True)
    create_notification(recipient=follow.follower, sender=request.user, notif_type='follow_accepted',
                        follow=follow, message=f'{request.user.username} accepted your follow request')
    messages.success(request, f'Accepted {follow.follower.username}\'s follow request')
    return redirect('follow-requests')


@login_required
@require_POST
def reject_follow(request, follow_id):
    follow = get_object_or_404(Follow, id=follow_id, following=request.user, status='pending')
    Notification.objects.filter(recipient=request.user, sender=follow.follower, notification_type='follow_request').update(is_read=True)
    follow.delete(); messages.success(request, 'Follow request rejected.'); return redirect('follow-requests')


@login_required
def followers_list(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, 'blog/followers.html', {
        'profile_user': user,
        'followers': Follow.objects.filter(following=user, status='accepted').select_related('follower', 'follower__profile')
    })


@login_required
def following_list(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, 'blog/following.html', {
        'profile_user': user,
        'following': Follow.objects.filter(follower=user, status='accepted').select_related('following', 'following__profile')
    })


@login_required
def notifications_list(request):
    notifications = Notification.objects.filter(recipient=request.user).select_related('sender', 'post')
    notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'blog/notifications.html', {'notifications': notifications})


@login_required
def notifications_poll(request):
    unread = Notification.objects.filter(recipient=request.user, is_read=False)
    items = [{'id': n.id, 'message': n.message, 'type': n.notification_type, 'time': n.created_at.isoformat()} for n in unread[:10]]
    return JsonResponse({'count': unread.count(), 'items': items})


@login_required
def mark_notification_read(request, notification_id):
    notif = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notif.is_read = True; notif.save()
    return JsonResponse({'status': 'success'})


def tag_autocomplete(request):
    q = request.GET.get('q', '')
    tags = Tag.objects.filter(name__icontains=q).values('name', 'slug')[:15]
    return JsonResponse({'tags': list(tags)})
