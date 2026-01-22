from django.urls import path
from . import views

urlpatterns = [
    # Authentification
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards
    path('directeur/dashboard/', views.directeur_dashboard, name='directeur_dashboard'),
    path('responsable/dashboard/', views.responsable_dashboard, name='responsable_dashboard'),
    
    # Demandes de formation (Directeur)
    path('directeur/demande/creer/', views.creer_demande_formation, name='creer_demande'),
    path('directeur/demande/<int:demande_id>/', views.voir_demande, name='voir_demande'),
    path('directeur/mes-demandes/', views.mes_demandes, name='mes_demandes'),
    path('directeur/statut/', views.statut_demande, name='statut_demande'),
    
    # Gestion des employés (Responsable)
    path('responsable/employes/', views.liste_employes, name='liste_employes'),
    path('responsable/employes/ajouter/', views.ajouter_employe, name='ajouter_employe'),
    path('responsable/employes/<int:employe_id>/modifier/', views.modifier_employe, name='modifier_employe'),
    path('responsable/employes/<int:employe_id>/supprimer/', views.supprimer_employe, name='supprimer_employe'),
    
    # Gestion des formations (Responsable)
    path('responsable/formations/', views.liste_formations, name='liste_formations'),
    path('responsable/formations/ajouter/', views.ajouter_formation, name='ajouter_formation'),
    path('responsable/formations/<int:formation_id>/modifier/', views.modifier_formation, name='modifier_formation'),
    path('responsable/formations/<int:formation_id>/supprimer/', views.supprimer_formation, name='supprimer_formation'),
    
    # Gestion des directions (Responsable)
    path('responsable/directions/', views.liste_directions, name='liste_directions'),
    
    # Gestion des demandes (Responsable)
    path('responsable/demandes/', views.liste_demandes, name='liste_demandes'),
    
    # Rapports et exports (Responsable)
    path('responsable/rapports/', views.rapports_dashboard, name='rapports_dashboard'),
    path('responsable/demande/<int:demande_id>/pdf/', views.exporter_demande_pdf, name='exporter_demande_pdf'),
    path('responsable/rapport-complet/pdf/', views.exporter_rapport_complet_pdf, name='exporter_rapport_complet_pdf'),
    
    # Gestion des utilisateurs (Responsable)
    path('responsable/utilisateurs/', views.liste_utilisateurs, name='liste_utilisateurs'),
]