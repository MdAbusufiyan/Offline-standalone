from django.shortcuts import render
from .models import Ticket

def dashboard(request):
    tickets = Ticket.objects.all().order_by('-created_at')

    return render(request, 'ticket/dashboard.html',{
        'ticket': tickets
    })