from django import forms
from .models import ProductMessage 
class MessageForm(forms.ModelForm):
    class Meta:
        model = ProductMessage
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows':4, 'placeholder':'Ask a question or leave a note...'})
        }
