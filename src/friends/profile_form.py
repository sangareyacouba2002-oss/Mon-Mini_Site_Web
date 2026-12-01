from django import forms
from .models import ProfileUser


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=False,label="Prénom")
    last_name = forms.CharField(max_length=100, required=False,label="Nom de famille")
    class Meta:
        model = ProfileUser
        fields = ['photo_profile',
                  'couverture',
                  'bio', 'ville', 'telephone', 'website',]
        labels = {
            'photo_profile': 'Photo de profile',
            'couverture' : 'Photo de couverture',
            'bio': 'Biographie',
            'ville': 'Ville Actuelle',
            'telephone': 'Numero de telephone',
            'website': 'Site web / portfolio',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows':3,
                                         'placeholder': 'Parlez un peu de vous(Votre passion, votre technologie preferées...)'}),
            'ville': forms.TextInput(attrs={'placeholder': 'Ex: Abidjan, Touba, Man'}),
            'website': forms.URLInput(attrs={'placeholder': 'https:// votre-portfolio.com'}),
        }
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if self.instance and self.instance.user:
                self.fields['first_name'].initial = self.instance.user.first_name
                self.fields['last_name'].initial = self.instance.user.last_name