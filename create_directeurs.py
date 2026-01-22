from django.contrib.auth.models import User
from formations.models import UserProfile, Direction

# Liste des directeurs à créer
directeurs_info = [
    {
        'username': 'dir_informatique',
        'password': 'info2024',
        'email': 'mohamed.trabelsi@entreprise.tn',
        'first_name': 'Mohamed',
        'last_name': 'Trabelsi',
        'direction_nom': 'Direction Informatique',
        'direction_desc': 'Direction des systèmes d\'information',
        'telephone': '21698765432'
    },
    {
        'username': 'dir_rh',
        'password': 'rh2024',
        'email': 'fatma.benahmed@entreprise.tn',
        'first_name': 'Fatma',
        'last_name': 'Ben Ahmed',
        'direction_nom': 'Direction Ressources Humaines',
        'direction_desc': 'Direction de la gestion RH',
        'telephone': '21655443322'
    },
    {
        'username': 'dir_finance',
        'password': 'finance2024',
        'email': 'ali.mansour@entreprise.tn',
        'first_name': 'Ali',
        'last_name': 'Mansour',
        'direction_nom': 'Direction Financière',
        'direction_desc': 'Direction comptabilité et finances',
        'telephone': '21622334455'
    },
    {
        'username': 'dir_commercial',
        'password': 'com2024',
        'email': 'salma.khediri@entreprise.tn',
        'first_name': 'Salma',
        'last_name': 'Khediri',
        'direction_nom': 'Direction Commerciale',
        'direction_desc': 'Direction des ventes',
        'telephone': '21644556677'
    },
     {
        'username': 'dir_hebergement',
        'password': 'heber2024',
        'email': 'borji.Karim@entreprise.tn',
        'first_name': 'Karim',
        'last_name': 'Borji',
        'direction_nom': 'Direction hébergement',
        'direction_desc': 'Direction hébergement',
        'telephone': '21644556678'
    },
    {
        'username': 'dir_assistant',
        'password': 'assis2024',
        'email': 'Foued.Jrissi@entreprise.tn',
        'first_name': 'Foued',
        'last_name': 'Jrissi',
        'direction_nom': 'Direction assistant',
        'direction_desc': 'Direction assistant',
        'telephone': '21633445564'
    }
    {
        'username': 'dir_direction_de_projet',
        'password': 'proj2024',
        'email': 'Hamid.Zengui@entreprise.tn',
        'first_name': 'Hamid',
        'last_name': 'Zengui',
        'direction_nom': 'Direction direction de projet',
        'direction_desc': 'Direction direction de projet',
        'telephone': '21633445560'
    }
]

# Boucle pour créer chaque directeur
print("="*60)
print("🚀 CRÉATION DES DIRECTEURS")
print("="*60)

for info in directeurs_info:
    print(f"\n🔄 Création de {info['first_name']} {info['last_name']}...")
    
    # Supprimer si existe déjà (pour éviter les doublons)
    User.objects.filter(username=info['username']).delete()
    Direction.objects.filter(nom=info['direction_nom']).delete()
    
    # 1. Créer la Direction
    direction = Direction.objects.create(
        nom=info['direction_nom'],
        description=info['direction_desc']
    )
    
    # 2. Créer l'utilisateur Directeur
    directeur = User.objects.create_user(
        username=info['username'],
        password=info['password'],
        email=info['email'],
        first_name=info['first_name'],
        last_name=info['last_name'],
        is_staff=False,       # PAS d'accès admin
        is_superuser=False
    )
    
    # 3. Créer le profil
    UserProfile.objects.create(
        user=directeur,
        role='directeur',
        telephone=info['telephone']
    )
    
    # 4. Assigner le directeur à la direction
    direction.directeur = directeur
    direction.save()
    
    print(f"✅ Directeur créé : {directeur.username}")
    print(f"   Password : {info['password']}")
    print(f"   Direction : {direction.nom}")

print("\n" + "="*60)
print("✅ TOUS LES DIRECTEURS ONT ÉTÉ CRÉÉS !")
print("="*60)

print("\n📋 RÉCAPITULATIF DES COMPTES :\n")

for i, info in enumerate(directeurs_info, 1):
    print(f"{i}. {info['direction_nom']}")
    print(f"   Nom: {info['first_name']} {info['last_name']}")
    print(f"   Username: {info['username']}")
    print(f"   Password: {info['password']}")
    print(f"   Email: {info['email']}")
    print()

print("="*60)
print("🌐 Connexion : http://127.0.0.1:8000/login/")
print("="*60)