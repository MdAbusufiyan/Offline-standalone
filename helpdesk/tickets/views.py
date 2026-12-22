from django.shortcuts import render, redirect
from .models import Ticket
from .forms import TicketForm
from django.shortcuts import get_object_or_404
from django.contrib import messages

def dashboard(request):

    status =  request.GET.get('status')
    priority = request.GET.get('priority')
    search = request.GET.get('search','').strip()

    tickets = Ticket.objects.all().order_by('-created_at')

    if status:
        tickets = tickets.filter(status=status)

    if priority:
        tickets = tickets.filter(priority=priority)

    if search:
        tickets = tickets.filter(title__icontains=search)

    return render(request, 'tickets/dashboard.html', {
        'tickets': tickets,
        'total_tickets': Ticket.objects.count(),
        'open_tickets': Ticket.objects.filter(status='Open').count(),
        'in_progress_tickets': Ticket.objects.filter(status='In Progress').count(),
        'resolved_tickres': Ticket.objects.filter(status='Resolved').count(),
        'selected_status': status,
        'selected_priority': priority,
        'search': search
    })

def create_ticket(request):

    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket created sucessfully')
            return redirect('dashboard')
    else:
        form = TicketForm()

    return render(request, 'tickets/ticket_form.html', {
        'form': form
    })

def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    return render(request, 'tickets/ticket_detail.html',{
        'ticket': ticket
    })

def edit_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)

        if form.is_valid():
            form.save()
            messages.success(request, 'Ticket updated sucessfully')
            return redirect('ticket_details', ticket_id=ticket.id)

    else:
        form = TicketForm(instance=ticket)

    return render(request, 'ticket/ticket_form.html',{
        'form':form
    })

def delete_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id= ticket_id)

    if request.method == 'POST':
        ticket.delete()
        messages.success(request, 'Ticket deleted successfully.')
        return redirect('dashboard')

    return render (request, 'tickets/ticket_confirm_delete.html', {
        'ticket':ticket
    })
