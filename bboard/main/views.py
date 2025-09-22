from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, Http404
from django.template import TemplateDoesNotExist
from django.template.loader import get_template
from django.urls import reverse_lazy

from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin

from django.views.generic import ListView, CreateView, DetailView
from django.views.generic.edit import UpdateView, DeleteView

from django.db.models import Q

from .models import User, Announcement, Comment
from .forms import (
    RegisterForm,
    LoginForm,
    ChangeNameForm,
    ChangeEmailForm,
    AnnouncementForm,
    CommentForm,
)

def index(request):
    announcements = Announcement.objects.all().order_by('-created_at')[:9]
    return render(request, 'main/index.html', {'announcements': announcements})

def other_page(request, page):
    try:
        template = get_template('main/' + page + '.html')
    except TemplateDoesNotExist:
        raise Http404
    return HttpResponse(template.render(request=request))

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Регистрация прошла успешно!")
            login(request, user)  # сразу логиним после регистрации
            return redirect("main:index")
    else:
        form = RegisterForm()
    return render(request, "main/register.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Добро пожаловать, {user.name}!")
                return redirect("main:index")
            else:
                messages.error(request, "Неверный email или пароль")
    else:
        form = LoginForm()
    return render(request, "main/login.html", {"form": form})

class UserPasswordChangeView(LoginRequiredMixin, SuccessMessageMixin, PasswordChangeView):
    template_name = 'main/change_pass.html'
    success_url = reverse_lazy('main:change_pass')
    success_message = "Пароль успешно изменён!"
    
class ChangeNameView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    form_class = ChangeNameForm
    template_name = 'main/change_name.html'
    success_url = reverse_lazy('main:change_name')
    success_message = "Имя успешно изменено!"

    def get_object(self, queryset=None):
        return self.request.user    
    
class ChangeEmailView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    form_class = ChangeEmailForm
    template_name = 'main/change_email.html'
    success_url = reverse_lazy('main:change_email')
    success_message = "Email успешно изменён!"

    def get_object(self, queryset=None):
        return self.request.user    
    
class DeleteProfileView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = User
    template_name = 'main/delete_profile.html'
    success_url = reverse_lazy('main:index')  # перенаправляем на главную

    def get_object(self, queryset=None):
        return self.request.user

    def delete(self, request, *args, **kwargs):
        logout(request)
        return super().delete(request, *args, **kwargs)    
    
class MyAnnouncementsView(LoginRequiredMixin, ListView):
    model = Announcement
    template_name = 'main/my_announcements.html'
    context_object_name = 'announcements'
    paginate_by = 5  # по 5 объявлений на страницу

    def get_queryset(self):
        return Announcement.objects.filter(user=self.request.user).order_by('-created_at')

class AnnouncementCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = 'main/announcement_form.html'
    success_url = reverse_lazy('main:my_announcements')
    success_message = "Объявление успешно добавлено!"

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
class AnnouncementUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = 'main/announcement_form.html'
    success_message = "Объявление успешно обновлено!"

    def get_success_url(self):
        return reverse_lazy('main:announcement_detail', kwargs={'pk': self.object.pk})

    def get_queryset(self):
        return Announcement.objects.filter(user=self.request.user)

class AnnouncementDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Announcement
    template_name = 'main/announcement_confirm_delete.html'
    success_url = reverse_lazy('main:my_announcements')
    success_message = "Объявление успешно удалено!"

    def get_queryset(self):
        return Announcement.objects.filter(user=self.request.user)    
    
class CategoryAnnouncementsView(ListView):
    model = Announcement
    template_name = 'main/category_announcements.html'
    context_object_name = 'announcements'
    paginate_by = 5

    def get_queryset(self):
        category = self.kwargs['category']
        qs = Announcement.objects.filter(heading=category).order_by('-created_at')

        query = self.request.GET.get('q')
        if query:
            qs = qs.filter(title__icontains=query)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.kwargs['category']
        context['query'] = self.request.GET.get('q', '')
        return context
    
def announcement_detail(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    comments = Comment.objects.filter(announcement=announcement).order_by("-created_at")

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user  # текущий пользователь
            comment.announcement = announcement
            comment.save()
            return redirect("main:announcement_detail", pk=announcement.pk)
    else:
        form = CommentForm()

    return render(request, "main/announcement_detail.html", {
        "announcement": announcement,
        "comments": comments,
        "form": form
    })    
    
class AnnouncementDetailView(DetailView):
    model = Announcement
    template_name = 'main/announcement_detail.html'
    context_object_name = 'announcement'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = Comment.objects.filter(announcement=self.object).order_by('-created_at')
        context['form'] = kwargs.get('form') or CommentForm()
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Войдите, чтобы оставить комментарий.")
            return redirect('main:login')

        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.announcement = self.object
            comment.save()
            messages.success(request, "Комментарий добавлен.")
            return redirect('main:announcement_detail', pk=self.object.pk)
        context = self.get_context_data(form=form)
        return self.render_to_response(context)    
    
class CommentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'main/comment_form.html'

    def test_func(self):
        return self.get_object().user == self.request.user

    def get_success_url(self):
        return reverse_lazy('main:announcement_detail', kwargs={'pk': self.object.announcement.pk})

class CommentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Comment
    template_name = "main/comment_delete.html"  
    success_url = reverse_lazy("main:index")
    
    def test_func(self):
        return self.get_object().user == self.request.user

    def get_success_url(self):
        return reverse_lazy('main:announcement_detail', kwargs={'pk': self.object.announcement.pk})    