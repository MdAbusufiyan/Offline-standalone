from django.db import models

class Ticket(models.Model):

    PRIOITY_CHOICES = [
        ('Low','Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]

    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Resloved', 'Resloved'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    priority = models.CharField(
        max_length=10,
        choices=PRIOITY_CHOICES,
        default='Low'
    )

    status = models.CharField(
        max_length= 20,
        choices=STATUS_CHOICES,
        default='Open'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def S__str__(self):
        return self.title