from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

# Modèle pour le profil utilisateur
class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('directeur', 'Directeur de direction'),
        ('responsable', 'Responsable de formation'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    telephone = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"


# Modèle pour les directions
class Direction(models.Model):
    nom = models.CharField(max_length=200, unique=True)
    directeur = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='direction_dirigee')
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Direction"
        verbose_name_plural = "Directions"
        ordering = ['nom']


# Modèle pour les employés
class Employe(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='employes')
    poste = models.CharField(max_length=200)
    matricule = models.CharField(max_length=50, unique=True)
    date_embauche = models.DateField()
    
    def __str__(self):
        return f"{self.prenom} {self.nom} - {self.matricule}"
    
    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ['nom', 'prenom']


# Modèle pour les formations
class Formation(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()
    duree = models.IntegerField(help_text="Durée en heures")
    cout_par_personne = models.DecimalField(max_digits=10, decimal_places=2)
    nb_participants_min = models.IntegerField(validators=[MinValueValidator(1)])
    nb_participants_max = models.IntegerField(validators=[MinValueValidator(1)])
    budget_max = models.DecimalField(max_digits=12, decimal_places=2)
    organisme = models.CharField(max_length=200, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.titre
    
    class Meta:
        verbose_name = "Formation"
        verbose_name_plural = "Formations"
        ordering = ['titre']


# Modèle pour les demandes de formation
class DemandeFormation(models.Model):
    STATUT_CHOICES = [
        ('brouillon', 'Brouillon'),
        ('envoyee', 'Envoyée'),
        ('en_cours', 'En cours de traitement'),
        ('validee', 'Validée'),
        ('rejetee', 'Rejetée'),
    ]
    
    directeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='demandes')
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='demandes')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='brouillon')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_soumission = models.DateTimeField(null=True, blank=True)
    date_traitement = models.DateTimeField(null=True, blank=True)
    informations_complementaires = models.TextField(blank=True)
    est_soumise = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Demande {self.direction.nom} - {self.get_statut_display()}"
    
    class Meta:
        verbose_name = "Demande de formation"
        verbose_name_plural = "Demandes de formation"
        ordering = ['-date_creation']


# Table intermédiaire pour les formations demandées
class FormationDemandee(models.Model):
    demande = models.ForeignKey(DemandeFormation, on_delete=models.CASCADE, related_name='formations_demandees')
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE)
    employes = models.ManyToManyField(Employe, related_name='formations_demandees')
    ordre = models.IntegerField(default=1)
    
    def __str__(self):
        return f"{self.demande} - {self.formation.titre}"
    
    class Meta:
        verbose_name = "Formation demandée"
        verbose_name_plural = "Formations demandées"
        unique_together = ['demande', 'formation']


# Modèle pour le résultat final
class ResultatFormation(models.Model):
    demande = models.OneToOneField(DemandeFormation, on_delete=models.CASCADE, related_name='resultat')
    date_generation = models.DateTimeField(auto_now_add=True)
    cout_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commentaire_responsable = models.TextField(blank=True)
    pdf_genere = models.FileField(upload_to='resultats_pdf/', null=True, blank=True)
    
    def __str__(self):
        return f"Résultat - {self.demande}"
    
    class Meta:
        verbose_name = "Résultat de formation"
        verbose_name_plural = "Résultats de formation"


# Table pour les formations validées dans le résultat
class FormationValidee(models.Model):
    resultat = models.ForeignKey(ResultatFormation, on_delete=models.CASCADE, related_name='formations_validees')
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE)
    employes_retenus = models.ManyToManyField(Employe, related_name='formations_validees')
    cout_final = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.formation.titre} - {self.cout_final}€"
    
    class Meta:
        verbose_name = "Formation validée"
        verbose_name_plural = "Formations validées"