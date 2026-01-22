from django import forms
from .models import DemandeFormation, Formation, Employe, FormationDemandee

class DemandeFormationForm(forms.ModelForm):
    """
    Formulaire pour créer une demande de formation
    """
    # Champs pour sélectionner jusqu'à 3 formations
    formation_1 = forms.ModelChoiceField(
        queryset=Formation.objects.all(),
        required=True,
        label="Formation 1 (obligatoire)",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    formation_2 = forms.ModelChoiceField(
        queryset=Formation.objects.all(),
        required=False,
        label="Formation 2 (optionnelle)",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    formation_3 = forms.ModelChoiceField(
        queryset=Formation.objects.all(),
        required=False,
        label="Formation 3 (optionnelle)",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    # Champ pour sélectionner les employés (entre 2 et 10)
    employes = forms.ModelMultipleChoiceField(
        queryset=Employe.objects.none(),  # Sera filtré par direction
        required=True,
        label="Sélectionner les employés (minimum 2, maximum 10)",
        widget=forms.CheckboxSelectMultiple(),
        help_text="Cochez entre 2 et 10 employés"
    )
    
    class Meta:
        model = DemandeFormation
        fields = ['informations_complementaires']
        widgets = {
            'informations_complementaires': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Informations complémentaires (optionnel)'
            })
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filtrer les employés par la direction du directeur
        if user and hasattr(user, 'direction_dirigee'):
            self.fields['employes'].queryset = Employe.objects.filter(
                direction=user.direction_dirigee
            )
    
    def clean_employes(self):
        """Validation : entre 2 et 10 employés"""
        employes = self.cleaned_data.get('employes')
        
        if not employes:
            raise forms.ValidationError("Vous devez sélectionner au moins 2 employés.")
        
        if len(employes) < 2:
            raise forms.ValidationError("Vous devez sélectionner au moins 2 employés.")
        
        if len(employes) > 10:
            raise forms.ValidationError("Vous ne pouvez pas sélectionner plus de 10 employés.")
        
        return employes
    
    def clean(self):
        """Validation globale du formulaire"""
        cleaned_data = super().clean()
        
        formation_1 = cleaned_data.get('formation_1')
        formation_2 = cleaned_data.get('formation_2')
        formation_3 = cleaned_data.get('formation_3')
        
        # Vérifier qu'il y a au moins une formation
        if not formation_1:
            raise forms.ValidationError("Vous devez sélectionner au moins une formation.")
        
        # Vérifier qu'il n'y a pas de doublons
        formations = [f for f in [formation_1, formation_2, formation_3] if f]
        if len(formations) != len(set(formations)):
            raise forms.ValidationError("Vous ne pouvez pas sélectionner la même formation plusieurs fois.")
        
        return cleaned_data


class EmployeForm(forms.ModelForm):
    """Formulaire pour créer/modifier un employé"""
    
    class Meta:
        model = Employe
        fields = ['nom', 'prenom', 'email', 'direction', 'poste', 'matricule', 'date_embauche']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
            'direction': forms.Select(attrs={'class': 'form-control'}),
            'poste': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Poste'}),
            'matricule': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Matricule'}),
            'date_embauche': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class FormationForm(forms.ModelForm):
    """Formulaire pour créer/modifier une formation"""
    
    class Meta:
        model = Formation
        fields = ['titre', 'description', 'duree', 'cout_par_personne', 'nb_participants_min', 
                  'nb_participants_max', 'budget_max', 'organisme']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre de la formation'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description'}),
            'duree': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Durée en heures'}),
            'cout_par_personne': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Coût par personne'}),
            'nb_participants_min': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Nombre minimum'}),
            'nb_participants_max': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Nombre maximum'}),
            'budget_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Budget maximum'}),
            'organisme': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Organisme formateur'}),
        }