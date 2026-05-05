from django.shortcuts import render, get_object_or_404
from .models import BlogPost, Category, Tag, Comment
from django.core.paginator import Paginator
from .forms import CommentForm
from django.contrib import messages

# Create your views here.

def blog_list(request):
    category_slug = request.GET.get('category')
    tag_slug = request.GET.get('tag')
    posts = BlogPost.objects.filter(is_published=True).order_by('-published_at')
    categories = Category.objects.all()
    tags = Tag.objects.all()
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    if tag_slug:
        posts = posts.filter(tags__slug=tag_slug)
    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'blog/blog_list.html', {
        'posts': page_obj.object_list,
        'page_obj': page_obj,
        'categories': categories,
        'tags': tags,
        'selected_category': category_slug,
        'selected_tag': tag_slug,
    })

def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    related_posts = BlogPost.objects.filter(category=post.category, is_published=True).exclude(pk=post.pk)[:3]
    comments = post.comments.filter(is_approved=True).order_by('-created_at')
    form = CommentForm()
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            if request.user.is_authenticated:
                comment.user = request.user
                if not comment.name:
                    comment.name = request.user.get_full_name() or request.user.username
                if not comment.email:
                    comment.email = request.user.email
            comment.save()
            messages.success(request, 'Your comment has been posted!')
            form = CommentForm()  # reset form
        else:
            messages.error(request, 'There was an error with your comment. Please check the form.')
    return render(request, 'blog/blog_detail.html', {
        'post': post,
        'related_posts': related_posts,
        'comments': comments,
        'form': form,
    })
