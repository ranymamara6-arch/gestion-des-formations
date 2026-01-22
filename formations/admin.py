from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import (
    UserProfile, Direction, Employe, Formation,
    DemandeFormation, FormationDemandee, ResultatFormation, FormationValidee
)

# Inline pour le profil utilisateur
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profil'
    fk_name = 'user'

# Étendre l'admin User
class CustomUserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'profile__role')
    
    def get_role(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.get_role_display()
        return '-'
    get_role.short_description = 'Rôle'

# Re-enregistrer UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Admin pour UserProfile
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'telephone')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')

# Admin pour Direction
@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ('nom', 'directeur', 'date_creation')
    search_fields = ('nom', 'directeur__username')
    list_filter = ('date_creation',)

# Admin pour Employe
@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'direction', 'poste', 'email')
    list_filter = ('direction', 'date_embauche')
    search_fields = ('nom', 'prenom', 'matricule', 'email')

# Admin pour Formation
@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ('titre', 'duree', 'cout_par_personne', 'nb_participants_min', 'nb_participants_max', 'budget_max')
    list_filter = ('date_creation',)
    search_fields = ('titre', 'organisme')

# Admin pour DemandeFormation
@admin.register(DemandeFormation)
class DemandeFormationAdmin(admin.ModelAdmin):
    list_display = ('direction', 'directeur', 'statut', 'date_creation', 'date_soumission', 'est_soumise')
    list_filter = ('statut', 'est_soumise', 'date_creation')
    search_fields = ('direction__nom', 'directeur__username')
    readonly_fields = ('date_creation', 'date_soumission', 'date_traitement')

# Admin pour FormationDemandee
@admin.register(FormationDemandee)
class FormationDemandeeAdmin(admin.ModelAdmin):
    list_display = ('demande', 'formation', 'ordre')
    list_filter = ('formation',)
    filter_horizontal = ('employes',)

# Admin pour ResultatFormation
@admin.register(ResultatFormation)
class ResultatFormationAdmin(admin.ModelAdmin):
    list_display = ('demande', 'cout_total', 'date_generation')
    readonly_fields = ('date_generation',)

# Admin pour FormationValidee
@admin.register(FormationValidee)
class FormationValideeAdmin(admin.ModelAdmin):
    list_display = ('resultat', 'formation', 'cout_final')
    filter_horizontal = ('employes_retenus',)

# Personnalisation du site admin
admin.site.site_header = "Administration - Gestion des Formations"
admin.site.site_title = "Gestion des Formations"
admin.site.index_title = "Tableau de bord administrateur"