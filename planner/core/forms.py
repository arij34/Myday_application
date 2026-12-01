from django import forms

from .models import Category


class DateInput(forms.DateInput):
    """Champ date HTML5 : le format ISO est obligatoire pour que le navigateur affiche la valeur."""
    input_type = "date"

    def __init__(self, attrs=None, format="%Y-%m-%d"):
        super().__init__(attrs=attrs, format=format)


class CategoryForm(forms.ModelForm):
    color = forms.CharField(label="Couleur", initial="#D9B8A7")

    class Meta:
        model = Category
        fields = ["name", "color"]
        labels = {"name": "Nom de la catégorie", "color": "Couleur"}