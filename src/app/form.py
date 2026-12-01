from django.core.exceptions import ValidationError
from django import forms
from django.utils import timezone
from select import select

from app.models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title','content','date', 'image','published','visibilite','video',]
        labels = {
            'title':'Titre', 'content':'Contenu', 'date':'Date de creation',
            'image':'Image de couverture','published':'Publier maintenant',
            'visibilite':'Choisir ceux qui vont voir le post',
            'video':'la video',
        }
        widgets={
            'title':forms.TextInput(attrs={'class':'form-control'}),
             'content': forms.TextInput(attrs={'rows':6,'class':'form-control'}),
             'visibilite': forms.Select(attrs={'class': 'form-control','id':'visibilite-select'}),
             'date': forms.DateInput(attrs={'type':'date','class':'form-control'}),
              'published': forms.CheckboxInput(attrs={'class ':'form-check-input'}),
        }
        def clean_date(self):
            date = self.cleaned_data.get('date')
            if date and date > timezone.now().date():
                raise ValidationError("La date de publication ne peut pas etre dand le future")
            return date