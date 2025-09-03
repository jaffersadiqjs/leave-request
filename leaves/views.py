from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import LeaveRequest
from .forms import LeaveRequestForm

class LeaveListView(LoginRequiredMixin, ListView):
    model = LeaveRequest
    template_name = 'leaves/leave_list.html'
    context_object_name = 'leaves'

    def get_queryset(self):
        if self.request.user.is_superuser or self.request.user.is_staff:
            return LeaveRequest.objects.all()
        return LeaveRequest.objects.filter(employee=self.request.user)


class LeaveCreateView(LoginRequiredMixin, CreateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leaves/leave_form.html'
    success_url = '/'

    def form_valid(self, form):
        form.instance.employee = self.request.user
        return super().form_valid(form)


class LeaveUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = LeaveRequest
    fields = ['reason', 'status']
    template_name = 'leaves/leave_form.html'
    success_url = '/'

    def test_func(self):
        leave = self.get_object()
        # Employee can edit only their own requests if Pending
        if self.request.user == leave.employee and leave.status == 'Pending':
            return True
        # Staff can update status
        if self.request.user.is_staff or self.request.user.is_superuser:
            return True
        return False


class LeaveDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = LeaveRequest
    template_name = 'leaves/leave_confirm_delete.html'
    success_url = '/'

    def test_func(self):
        leave = self.get_object()
        # Employee can delete only their own requests
        if self.request.user == leave.employee:
            return True
        # Superuser can delete any request
        if self.request.user.is_superuser:
            return True
        return False
