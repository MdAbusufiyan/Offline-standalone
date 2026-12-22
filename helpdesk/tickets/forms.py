from django import forms
from .models import Ticket

class TicketForm(forms.ModelForm):

    class Meta:
        model = Ticket
        fields = ['title', 'description', 'priority', 'status']

        def clean_title(self):
            title = self.clean_data.get('title')

            if not title.strip():
                raise forms.ValidationError(
                    "Ticket title cannot be empty"
                )
            return title.strip()

        def clean_description(self):
                    description = self.cleaned_data.get('description')
        
                    if not description.strip():
                        raise forms.ValidationError(
                            "Ticket description cannot be empty"
                        )
                    return description.strip()