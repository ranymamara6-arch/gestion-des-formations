from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse

def login_view(request):
    """
    Vue de connexion avec redirection automatique selon le rôle
    """
    # Si l'utilisateur est déjà connecté, rediriger selon son rôle
    if request.user.is_authenticated:
        return redirect_by_role(request.user)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Authentifier l'utilisateur
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Connexion réussie
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name() or user.username} !')
            
            # Redirection selon le rôle
            return redirect_by_role(user)
        else:
            # Échec de connexion
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    
    return render(request, 'formations/login.html')


def redirect_by_role(user):
    """
    Redirige l'utilisateur selon son rôle
    """
    # Si l'utilisateur est superuser ou staff -> Dashboard Responsable
    if user.is_superuser or user.is_staff:
        return redirect('responsable_dashboard')
    
    # Vérifier si l'utilisateur a un profil avec rôle
    if hasattr(user, 'profile'):
        if user.profile.role == 'responsable':
            return redirect('responsable_dashboard')
        elif user.profile.role == 'directeur':
            return redirect('directeur_dashboard')
    
    # Par défaut, rediriger vers le dashboard directeur
    return redirect('directeur_dashboard')


@login_required
def logout_view(request):
    """
    Déconnexion de l'utilisateur
    """
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')


@login_required
def directeur_dashboard(request):
    """
    Dashboard pour les directeurs
    """
    from .models import DemandeFormation
    
    # Vérifier que l'utilisateur est bien un directeur
    if request.user.is_superuser or request.user.is_staff:
        messages.warning(request, 'Accès non autorisé. Vous êtes un responsable.')
        return redirect('responsable_dashboard')
    
    if hasattr(request.user, 'profile') and request.user.profile.role == 'responsable':
        messages.warning(request, 'Accès non autorisé.')
        return redirect('responsable_dashboard')
    
    # Récupérer la demande du directeur
    demande = None
    if hasattr(request.user, 'direction_dirigee'):
        demande = DemandeFormation.objects.filter(
            directeur=request.user,
            direction=request.user.direction_dirigee
        ).first()
    
    context = {
        'user': request.user,
        'direction': getattr(request.user, 'direction_dirigee', None),
        'demande': demande,
    }
    return render(request, 'formations/directeur_dashboard.html', context)


@login_required
def responsable_dashboard(request):
    """
    Dashboard pour le responsable de formation (admin)
    """
    # Vérifier que l'utilisateur est bien un responsable
    if not (request.user.is_superuser or request.user.is_staff):
        if hasattr(request.user, 'profile') and request.user.profile.role != 'responsable':
            messages.warning(request, 'Accès non autorisé.')
            return redirect('directeur_dashboard')
    
    from .models import Direction, DemandeFormation, Formation, Employe
    
    # Statistiques
    total_directions = Direction.objects.count()
    total_formations = Formation.objects.count()
    total_employes = Employe.objects.count()
    total_demandes = DemandeFormation.objects.filter(est_soumise=True).count()
    
    # Demandes récentes
    demandes_recentes = DemandeFormation.objects.filter(est_soumise=True).order_by('-date_soumission')[:5]
    
    context = {
        'user': request.user,
        'total_directions': total_directions,
        'total_formations': total_formations,
        'total_employes': total_employes,
        'total_demandes': total_demandes,
        'demandes_recentes': demandes_recentes,
    }
    return render(request, 'formations/responsable_dashboard.html', context)


@login_required
def creer_demande_formation(request):
    """
    Vue pour créer une demande de formation (directeur uniquement)
    """
    from .models import DemandeFormation, FormationDemandee
    from .forms import DemandeFormationForm
    from django.utils import timezone
    
    # Vérifier que l'utilisateur est un directeur
    if request.user.is_superuser or request.user.is_staff:
        messages.warning(request, 'Cette page est réservée aux directeurs.')
        return redirect('responsable_dashboard')
    
    if hasattr(request.user, 'profile') and request.user.profile.role == 'responsable':
        messages.warning(request, 'Cette page est réservée aux directeurs.')
        return redirect('responsable_dashboard')
    
    # Vérifier que le directeur a une direction
    if not hasattr(request.user, 'direction_dirigee'):
        messages.error(request, 'Vous n\'êtes pas assigné à une direction.')
        return redirect('directeur_dashboard')
    
    direction = request.user.direction_dirigee
    
    # Vérifier si une demande existe déjà
    demande_existante = DemandeFormation.objects.filter(
        directeur=request.user,
        direction=direction
    ).first()
    
    if demande_existante and demande_existante.est_soumise:
        messages.warning(request, 'Vous avez déjà soumis une demande de formation.')
        return redirect('voir_demande', demande_id=demande_existante.id)
    
    if request.method == 'POST':
        form = DemandeFormationForm(request.POST, user=request.user)
        
        if form.is_valid():
            # Créer la demande
            demande = form.save(commit=False)
            demande.directeur = request.user
            demande.direction = direction
            demande.statut = 'envoyee'
            demande.est_soumise = True
            demande.date_soumission = timezone.now()
            demande.save()
            
            # Ajouter les formations sélectionnées
            formations = []
            if form.cleaned_data.get('formation_1'):
                formations.append(form.cleaned_data['formation_1'])
            if form.cleaned_data.get('formation_2'):
                formations.append(form.cleaned_data['formation_2'])
            if form.cleaned_data.get('formation_3'):
                formations.append(form.cleaned_data['formation_3'])
            
            for index, formation in enumerate(formations, start=1):
                formation_demandee = FormationDemandee.objects.create(
                    demande=demande,
                    formation=formation,
                    ordre=index
                )
                # Ajouter les employés
                formation_demandee.employes.set(form.cleaned_data['employes'])
            
            messages.success(request, 'Votre demande de formation a été soumise avec succès !')
            return redirect('voir_demande', demande_id=demande.id)
    else:
        form = DemandeFormationForm(user=request.user)
    
    context = {
        'form': form,
        'direction': direction,
    }
    return render(request, 'formations/creer_demande.html', context)


@login_required
def voir_demande(request, demande_id):
    """
    Vue pour consulter une demande de formation
    """
    from .models import DemandeFormation
    
    demande = DemandeFormation.objects.get(id=demande_id)
    
    # Vérifier que l'utilisateur a le droit de voir cette demande
    if request.user != demande.directeur and not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Vous n\'avez pas accès à cette demande.')
        return redirect('directeur_dashboard')
    
    formations_demandees = demande.formations_demandees.all()
    
    context = {
        'demande': demande,
        'formations_demandees': formations_demandees,
    }
    return render(request, 'formations/voir_demande.html', context)


# ==========================================
# VUES RESPONSABLE - GESTION EMPLOYÉS
# ==========================================

@login_required
def liste_employes(request):
    """Liste de tous les employés"""
    from .models import Employe
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    employes = Employe.objects.all().select_related('direction')
    
    context = {
        'employes': employes,
    }
    return render(request, 'formations/responsable/liste_employes.html', context)


@login_required
def ajouter_employe(request):
    """Ajouter un nouvel employé"""
    from .forms import EmployeForm
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    if request.method == 'POST':
        form = EmployeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employé ajouté avec succès !')
            return redirect('liste_employes')
    else:
        form = EmployeForm()
    
    context = {'form': form}
    return render(request, 'formations/responsable/form_employe.html', context)


@login_required
def modifier_employe(request, employe_id):
    """Modifier un employé"""
    from .models import Employe
    from .forms import EmployeForm
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    employe = Employe.objects.get(id=employe_id)
    
    if request.method == 'POST':
        form = EmployeForm(request.POST, instance=employe)
        if form.is_valid():
            form.save()
            messages.success(request, 'Employé modifié avec succès !')
            return redirect('liste_employes')
    else:
        form = EmployeForm(instance=employe)
    
    context = {'form': form, 'employe': employe}
    return render(request, 'formations/responsable/form_employe.html', context)


@login_required
def supprimer_employe(request, employe_id):
    """Supprimer un employé"""
    from .models import Employe
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    employe = Employe.objects.get(id=employe_id)
    
    if request.method == 'POST':
        employe.delete()
        messages.success(request, 'Employé supprimé avec succès !')
        return redirect('liste_employes')
    
    context = {'employe': employe}
    return render(request, 'formations/responsable/confirmer_suppression_employe.html', context)


# ==========================================
# VUES RESPONSABLE - GESTION FORMATIONS
# ==========================================

@login_required
def liste_formations(request):
    """Liste de toutes les formations"""
    from .models import Formation
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    formations = Formation.objects.all()
    
    context = {'formations': formations}
    return render(request, 'formations/responsable/liste_formations.html', context)


@login_required
def ajouter_formation(request):
    """Ajouter une nouvelle formation"""
    from .forms import FormationForm
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    if request.method == 'POST':
        form = FormationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Formation ajoutée avec succès !')
            return redirect('liste_formations')
    else:
        form = FormationForm()
    
    context = {'form': form}
    return render(request, 'formations/responsable/form_formation.html', context)


@login_required
def modifier_formation(request, formation_id):
    """Modifier une formation"""
    from .models import Formation
    from .forms import FormationForm
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    formation = Formation.objects.get(id=formation_id)
    
    if request.method == 'POST':
        form = FormationForm(request.POST, instance=formation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Formation modifiée avec succès !')
            return redirect('liste_formations')
    else:
        form = FormationForm(instance=formation)
    
    context = {'form': form, 'formation': formation}
    return render(request, 'formations/responsable/form_formation.html', context)


@login_required
def supprimer_formation(request, formation_id):
    """Supprimer une formation"""
    from .models import Formation
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    formation = Formation.objects.get(id=formation_id)
    
    if request.method == 'POST':
        formation.delete()
        messages.success(request, 'Formation supprimée avec succès !')
        return redirect('liste_formations')
    
    context = {'formation': formation}
    return render(request, 'formations/responsable/confirmer_suppression_formation.html', context)


# ==========================================
# VUES RESPONSABLE - GESTION DIRECTIONS
# ==========================================

@login_required
def liste_directions(request):
    """Liste de toutes les directions"""
    from .models import Direction
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    directions = Direction.objects.all().select_related('directeur')
    
    context = {'directions': directions}
    return render(request, 'formations/responsable/liste_directions.html', context)


@login_required
def liste_demandes(request):
    """Liste de toutes les demandes"""
    from .models import DemandeFormation
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    demandes = DemandeFormation.objects.filter(est_soumise=True).select_related('direction', 'directeur')
    
    context = {'demandes': demandes}
    return render(request, 'formations/responsable/liste_demandes.html', context)


# ==========================================
# VUES RESPONSABLE - RAPPORTS ET EXPORT PDF
# ==========================================

@login_required
def rapports_dashboard(request):
    """Dashboard des rapports et statistiques"""
    from .models import DemandeFormation, Formation, Employe, Direction
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    # Statistiques générales
    total_demandes = DemandeFormation.objects.filter(est_soumise=True).count()
    demandes_validees = DemandeFormation.objects.filter(statut='validee').count()
    demandes_en_cours = DemandeFormation.objects.filter(statut='en_cours').count()
    demandes_rejetees = DemandeFormation.objects.filter(statut='rejetee').count()
    
    total_formations = Formation.objects.count()
    total_employes = Employe.objects.count()
    total_directions = Direction.objects.count()
    
    # Demandes récentes
    demandes_recentes = DemandeFormation.objects.filter(est_soumise=True).order_by('-date_soumission')[:10]
    
    context = {
        'total_demandes': total_demandes,
        'demandes_validees': demandes_validees,
        'demandes_en_cours': demandes_en_cours,
        'demandes_rejetees': demandes_rejetees,
        'total_formations': total_formations,
        'total_employes': total_employes,
        'total_directions': total_directions,
        'demandes_recentes': demandes_recentes,
    }
    return render(request, 'formations/responsable/rapports_dashboard.html', context)


@login_required
def exporter_demande_pdf(request, demande_id):
    """Exporter une demande en PDF"""
    from .models import DemandeFormation
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import io
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    demande = DemandeFormation.objects.get(id=demande_id)
    formations_demandees = demande.formations_demandees.all()
    
    # Créer le PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Contenu du PDF
    elements = []
    
    # Titre
    elements.append(Paragraph("DEMANDE DE FORMATION", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Informations générales
    elements.append(Paragraph("Informations Générales", heading_style))
    
    info_data = [
        ['Direction:', demande.direction.nom],
        ['Directeur:', f"{demande.directeur.get_full_name() or demande.directeur.username}"],
        ['Date de soumission:', demande.date_soumission.strftime('%d/%m/%Y à %H:%M')],
        ['Statut:', demande.get_statut_display()],
    ]
    
    info_table = Table(info_data, colWidths=[5*cm, 12*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f9fafb')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1f2937')),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.8*cm))
    
    # Formations demandées
    elements.append(Paragraph("Formations Demandées", heading_style))
    
    for i, fd in enumerate(formations_demandees, 1):
        elements.append(Paragraph(f"<b>{i}. {fd.formation.titre}</b>", styles['Normal']))
        elements.append(Spacer(1, 0.2*cm))
        
        formation_info = [
            ['Description:', fd.formation.description],
            ['Durée:', f"{fd.formation.duree} heures"],
            ['Coût par personne:', f"{fd.formation.cout_par_personne} DT"],
            ['Organisme:', fd.formation.organisme or "Non spécifié"],
            ['Nombre d\'employés:', str(fd.employes.count())],
        ]
        
        formation_table = Table(formation_info, colWidths=[5*cm, 12*cm])
        formation_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f9fafb')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1f2937')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
        ]))
        
        elements.append(formation_table)
        elements.append(Spacer(1, 0.3*cm))
        
        # Liste des employés
        employes_list = ", ".join([f"{emp.prenom} {emp.nom}" for emp in fd.employes.all()])
        elements.append(Paragraph(f"<b>Employés:</b> {employes_list}", styles['Normal']))
        elements.append(Spacer(1, 0.5*cm))
    
    # Informations complémentaires
    if demande.informations_complementaires:
        elements.append(Paragraph("Informations Complémentaires", heading_style))
        elements.append(Paragraph(demande.informations_complementaires, styles['Normal']))
    
    # Générer le PDF
    doc.build(elements)
    
    # Retourner la réponse
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="demande_{demande.id}_{demande.direction.nom}.pdf"'
    
    return response


@login_required
def exporter_rapport_complet_pdf(request):
    """Exporter un rapport complet de toutes les demandes"""
    from .models import DemandeFormation, Direction
    from django.http import HttpResponse
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    import io
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    # Créer le PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=20, textColor=colors.HexColor('#1f2937'), spaceAfter=30, alignment=TA_CENTER)
    
    elements = []
    
    # Titre
    elements.append(Paragraph("RAPPORT COMPLET DES FORMATIONS", title_style))
    elements.append(Spacer(1, 1*cm))
    
    # Statistiques
    total_demandes = DemandeFormation.objects.filter(est_soumise=True).count()
    demandes_validees = DemandeFormation.objects.filter(statut='validee').count()
    demandes_en_cours = DemandeFormation.objects.filter(statut='en_cours').count()
    
    stats_data = [
        ['Total des demandes', str(total_demandes)],
        ['Demandes validées', str(demandes_validees)],
        ['Demandes en cours', str(demandes_en_cours)],
    ]
    
    stats_table = Table(stats_data, colWidths=[10*cm, 5*cm])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
    ]))
    
    elements.append(stats_table)
    elements.append(Spacer(1, 1*cm))
    
    # Liste des demandes
    demandes = DemandeFormation.objects.filter(est_soumise=True).order_by('-date_soumission')
    
    demandes_data = [['Direction', 'Directeur', 'Date', 'Statut']]
    
    for demande in demandes:
        demandes_data.append([
            demande.direction.nom,
            demande.directeur.get_full_name() or demande.directeur.username,
            demande.date_soumission.strftime('%d/%m/%Y'),
            demande.get_statut_display()
        ])
    
    demandes_table = Table(demandes_data, colWidths=[5*cm, 4*cm, 3*cm, 3*cm])
    demandes_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
    ]))
    
    elements.append(demandes_table)
    
    # Générer le PDF
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_complet_formations.pdf"'
    
    return response


# ==========================================
# VUES RESPONSABLE - GESTION UTILISATEURS
# ==========================================

@login_required
def liste_utilisateurs(request):
    """Liste de tous les utilisateurs"""
    from django.contrib.auth.models import User
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'Accès réservé au responsable.')
        return redirect('directeur_dashboard')
    
    utilisateurs = User.objects.all().select_related('profile')
    
    context = {'utilisateurs': utilisateurs}
    return render(request, 'formations/responsable/liste_utilisateurs.html', context)


# ==========================================
# VUES DIRECTEUR - FONCTIONNALITÉS SUPPLÉMENTAIRES
# ==========================================

@login_required
def mes_demandes(request):
    """
    Liste des demandes du directeur (historique)
    """
    from .models import DemandeFormation
    
    # Vérifier que l'utilisateur est un directeur
    if request.user.is_superuser or request.user.is_staff:
        messages.warning(request, 'Cette page est réservée aux directeurs.')
        return redirect('responsable_dashboard')
    
    # Récupérer toutes les demandes du directeur
    demandes = DemandeFormation.objects.filter(directeur=request.user).order_by('-date_creation')
    
    context = {
        'demandes': demandes,
    }
    return render(request, 'formations/directeur/mes_demandes.html', context)


@login_required
def statut_demande(request):
    """
    Voir le statut détaillé de la demande
    """
    from .models import DemandeFormation
    
    # Vérifier que l'utilisateur est un directeur
    if request.user.is_superuser or request.user.is_staff:
        messages.warning(request, 'Cette page est réservée aux directeurs.')
        return redirect('responsable_dashboard')
    
    # Récupérer la demande du directeur
    demande = DemandeFormation.objects.filter(
        directeur=request.user,
        est_soumise=True
    ).first()
    
    if not demande:
        messages.info(request, 'Vous n\'avez pas encore de demande soumise.')
        return redirect('directeur_dashboard')
    
    # Statistiques de la demande
    formations_demandees = demande.formations_demandees.all()
    total_employes = sum([fd.employes.count() for fd in formations_demandees])
    
    context = {
        'demande': demande,
        'formations_demandees': formations_demandees,
        'total_employes': total_employes,
    }
    return render(request, 'formations/directeur/statut_demande.html', context)