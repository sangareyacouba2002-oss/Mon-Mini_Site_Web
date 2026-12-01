from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from phonenumber_field.modelfields import PhoneNumberField
from friends.models import ProfileUser


class SignUpForm(UserCreationForm):
    username = forms.CharField(required=True, label = "Pseudo")
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True, label="Prenom")
    last_name = forms.CharField(max_length=100, required=True, label="Nom de famille")
    telephone = forms.CharField(max_length=17, min_length=9,required=True,
                                label="Telephone",
                                widget=forms.DateInput(attrs={'type': 'tel' ,'placeholder':'225 0XX XXX XXX',}))

    date_naissance = forms.DateField(required=True,
                                     label="Date de naissance",
                                     widget=forms.DateInput(attrs={'type': 'date',}))

    lieu_naissance= forms.CharField(max_length=100, required=True,
                                label="Lieu de naissance",)

    ville= forms.CharField(max_length=100, required=True,
                                label=" Ville de residence")

    class Meta:
        model = User
        fields = ('username','last_name','first_name', 'email','password1', 'password2',)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            user.profile_user.telephone = self.cleaned_data['telephone']
            user.profile_user.date_naissance = self.cleaned_data['date_naissance']
            user.profile_user.lieu_naissance= self.cleaned_data['lieu_naissance']
            user.profile_user.ville = self.cleaned_data['ville']
            user.profile_user.save()
        return user

