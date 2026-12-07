
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.contrib.auth.models import User

from django.views.generic import (
    TemplateView, ListView, DetailView,
    CreateView, UpdateView, DeleteView
)

from blog.models import Post, Comment,Category
from blog.forms import CommentForm, PostForm,UserUpdateForm,ProfileUpdateForm,RegistrationForm
from django.db.models import Q
from django.views.decorators.http import require_POST
from blog.models import Profile
from blog.forms import RegistrationForm
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str


# Create your views here.

class AboutView(TemplateView):
    template_name = 'about.html'


class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    paginate_by=5
      

    def get_queryset(self):
        query=self.request.GET.get('q')

        posts=Post.objects.filter(
            published_date__lte=timezone.now()
        )

        if query:
            posts=posts.filter(
            Q(title__icontains=query) | 
            Q(text__icontains=query)
        )
        return posts.order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context['categories']=Category.objects.all()
        return context
    
   

class CategoryPostListView(ListView):
    model=Post
    template_name='blog/post_list.html'
    context_object_name='post_list'
    paginate_by=5

    def get_queryset(self):
        category=get_object_or_404(Category,pk=self.kwargs['pk'])

        return Post.objects.filter(
            category=category,published_date__isnull=False,
            published_date__lte=timezone.now()
            ).order_by('-published_date')
    
    def get_context_data(self,**kwargs):
        context=super().get_context_data(**kwargs)
        context['categories']=Category.objects.all()
        return context
            
            


class PostDetailView(DetailView):
    model = Post


class PostCreateView(LoginRequiredMixin, CreateView):
    login_url = '/accounts/login/'
    form_class = PostForm
    model = Post

    def form_valid(self, form):
        form.instance.author=self.request.user
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, UpdateView):
    login_url = '/accounts/login/'
    form_class = PostForm
    model = Post

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user)


class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = Post
    success_url = reverse_lazy('post_list')

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user)


class DraftListView(LoginRequiredMixin, ListView):
    login_url = '/accounts/login/'
    model = Post
    template_name = 'blog/post_list.html'

    def get_queryset(self):
        return Post.objects.filter(
            author=self.request.user,
            published_date__isnull=True
        ).order_by('created_date')

class MyPostsView(LoginRequiredMixin, ListView):
    login_url='/accounts/login'
    model=Post
    template_name='blog/my_posts.html'
    context_object_name='posts'
    paginate_by=5

    def get_queryset(self):
        #get logged in users post
        posts=Post.objects.filter(
            author=self.request.user)
        #get the selected filter form url
        status=self.request.GET.get("status",'all')

        #apply the selected filter
        if status == 'published':
            posts=posts.filter(
                published_date__isnull=False
                )
        elif status == 'draft':
            posts=posts.filter(
                published_date__isnull=True
                )
        return posts.order_by('-created_date')
    
    def get_context_data(self, **kwargs):
         context=super().get_context_data(**kwargs)

         user_posts=Post.objects.filter(
             author=self.request.user
             )
         context['all_count']=user_posts.count()
         context['published_count']=user_posts.filter(
             published_date__isnull=False
         ).count()
         context['draft_count']=user_posts.filter(
             published_date__isnull=True
         ).count()
    
         context['selected_status']=self.request.GET.get(
                    'status','all'
                )
         return context

       
            


@login_required
def post_publish(request, pk):
    post = get_object_or_404(Post, pk=pk,author=request.user)
    post.publish()
    return redirect('post_detail', pk=pk)


@login_required
def add_comment_to_post(request, pk):
    post = get_object_or_404(Post, pk=pk,published_date__isnull=False)

    if request.method == 'POST':
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.author=request.user.username
            comment.post = post
            comment.approved_comment=True
            comment.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = CommentForm()

    return render(
        request,
        'blog/comment_form.html',
        {'form': form}
    )



@login_required
def comment_remove(request, pk):
    comment = get_object_or_404(
    Comment,
    Q(author=request.user.username) | 
    Q(post__author=request.user),
    pk=pk
    )
    post_pk = comment.post.pk
    comment.delete()
    return redirect('post_detail', pk=post_pk)

@login_required
def profile_view(request):
    profile = get_object_or_404(
        Profile,
        user=request.user
    )

    return render(
        request,
        'blog/profile.html',
        {'profile': profile}
    )

@login_required
def edit_profile(request):
    profile = get_object_or_404(Profile, user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile')

    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'blog/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

def public_profile(request, username):
    profile = get_object_or_404(
        Profile,
        user__username=username
    )

    posts = Post.objects.filter(
        author=profile.user,
        published_date__isnull=False
    ).order_by('-published_date')

    return render(request, 'blog/public_profile.html', {
        'profile': profile,
        'posts': posts
    })

def register(request):
    if request.method=='POST':
        form=RegistrationForm(request.POST)

        if form.is_valid():
            user=form.save(commit=False)
            user.is_active=False
            user.save()
            token=default_token_generator.make_token(user)
            uid=urlsafe_base64_encode(force_bytes(user.pk))
            activation_link=reverse('activate',
                                    kwargs={
                                        'uidb64':uid,
                                        'token':token
                                        }
                                    )
            activation_link=request.build_absolute_uri(activation_link)
            send_mail(
                'Activate your account',
                f'Click this link to activate your account:{activation_link}',
                'webmaster@localhost',
                [user.email]
                
            )
            return render(request,'blog/registration_email_sent.html')

    else:
        form=RegistrationForm()
    return render(request, 'blog/register.html', {'form': form})

def activate(request,uidb64,token):
        uid=force_str(urlsafe_base64_decode(uidb64))
        user = get_object_or_404(User, pk=uid)   

        if default_token_generator.check_token(user,token):
            user.is_active=True
            user.save()
            return render(request,'blog/activation_complete.html')
        else:
            return render(request,'blog/activation_invalid.html')    
        
