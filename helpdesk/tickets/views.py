from django.shortcuts import render, redirect
from .models import Ticket
from .forms import TicketForm


def dashboard(request):
    tickets = Ticket.objects.all().order_by('-created_at')

    return render(request, 'tickets/dashboard.html', {
        'tickets': tickets
    })

def create_ticket(request):

    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TicketForm()

    return render(request, 'tickets/ticket_form.html', {
        'form': form
    })