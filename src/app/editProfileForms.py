from django import forms
from.models import Profile

class ProfileEditForm(forms.ModelForm):
    class Meta :
        model = Profile
        fields = ['prenom', 'Ville', 'telephone', 'photo_profile', 'bio']
        widgets = {'prenom': forms.TextInput(attrs={'rows':3,'class':'form-control'}),
                   'telephone': forms.TextInput(attrs={'rows': 3, 'class': 'form-control'}),
                   'ville': forms.TextInput(attrs={'rows': 3, 'class': 'form-control'}),
                   'bio':forms.Textarea(attrs={'rows':3, 'class': 'form-control', 'placeholder':'Parlez de vous...'})}
