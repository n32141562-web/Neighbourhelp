from django import forms
from .models import EmergencyRequest, HelpOffer, EMERGENCY_TYPES


class EmergencyRequestForm(forms.ModelForm):
    emergency_type = forms.ChoiceField(
        choices=EMERGENCY_TYPES,
        widget=forms.Select(attrs={
            'class': 'form-input',
            'id': 'emergency-type-select'
        })
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'placeholder': 'Describe the emergency in detail — what happened, how urgent it is, who is affected...',
            'rows': 4
        })
    )
    location = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g. 12 Rose Street, Block B, Near Central Park'
        })
    )

    class Meta:
        model = EmergencyRequest
        fields = ['emergency_type', 'description', 'location']


class HelpOfferForm(forms.ModelForm):
    message = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'placeholder': 'Optional: Tell the requester how you can help...',
            'rows': 3
        })
    )

    class Meta:
        model = HelpOffer
        fields = ['message']
