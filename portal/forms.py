from django import forms
from django.utils import timezone
from .models import LEAVE_TYPES

class LeaveForm(forms.Form):
    kind = forms.ChoiceField(label='Leave type', choices=LEAVE_TYPES)
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    reason = forms.CharField(max_length=1000, widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add a short note for your manager…'}))
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key in ['start_date', 'end_date']:
            self.fields[key].widget.attrs['min'] = timezone.localdate().isoformat()
