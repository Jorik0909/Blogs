from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.views.generic import ListView, DetailView, CreateView, View, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth import login

# Create your views here.

class CustomLoginView(LoginView):
    template_name = "blog/login.html"
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = "blog:login"


class RegisterView(CreateView):
    template_name = "blog/register.html"
    form_class = UserCreationForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(reverse_lazy("blog:login"))

class PostListView(ListView):
    model = models.Post
    context_object_name = "posts"
    template_name = "blog/post_list.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.GET.get("q", "")
        if q:
            queryset = queryset.filter(title__icontains=q)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = PostSearchForm(self.request.GET)
        return context


class PostDetailView(DetailView):
    model = models.Post
    context_object_name = "post"
    template_name = "blog/post_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comment_form"] = CommentForm()
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("blog:login")

        self.object = self.get_object()
        comment_form = CommentForm(request.POST, request.FILES)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.author = request.user
            comment.post = self.object
            comment.save()
            return redirect("blog:post-detail", pk=comment.post.pk)
        else:
            context = self.get_context_data(object=self.object)
            context["comment_form"] = comment_form
            return self.render_to_response(context)


class PostCreateView(LoginRequiredMixin, CreateView):
    model = models.Post
    template_name = "blog/post_create.html"
    form_class = PostForm
    success_url = reverse_lazy("blog:post-list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserIsOwnerMixin, UpdateView):
    model = models.Post
    form_class = PostForm
    template_name = "blog/post_update.html"
    success_url = reverse_lazy("blog:post-list")


class PostDeleteView(LoginRequiredMixin, UserIsOwnerMixin, DeleteView):
    model = models.Post
    success_url = reverse_lazy("blog:post-list")
    template_name = "blog/post_delete_confirmation.html"

class CommentUpdateView(LoginRequiredMixin, UpdateView):
    model = models.Comment
    fields = ["content", "image"]
    template_name = "blog/edit_comment.html"

    def form_valid(self, form):
        comment = self.get_object()
        if comment.author != self.request.user:
            raise PermissionDenied("Ви не можете редагувати цей коментар.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("blog:post-detail", kwargs={"pk": self.object.post.pk})

class CommentDeleteView(LoginRequiredMixin, DeleteView):
    model = models.Comment
    template_name = "blog/delete_comment.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.filter(author=self.request.user)

    def get_success_url(self):
        return reverse_lazy("blog:post-detail", kwargs={"pk": self.object.post.pk})


class CommentLikeToggle(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        comment = get_object_or_404(models.Comment, pk=self.kwargs.get("pk"))
        like_qs = models.Like.objects.filter(comment=comment, user=request.user)
        if like_qs.exists():
            like_qs.delete()
        else:
            models.Like.objects.create(comment=comment, user=request.user)
        return HttpResponseRedirect(comment.get_absolute_url())


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = models.Profile
    context_object_name = "profile"
    template_name = "blog/profile.html"

    def get_object(self):
        profile, _ = models.Profile.objects.get_or_create(user=self.request.user)
        return profile


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = models.Profile
    form_class = ProfileForm
    template_name = "blog/profile_update.html"
    success_url = reverse_lazy("blog:profile")

    def get_object(self):
        profile, _ = models.Profile.objects.get_or_create(user=self.request.user)
        return profile
