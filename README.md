# LUCIFER BANK - Système de Gestion Bancaire

Un système complet de gestion bancaire développé avec Django, offrant une interface moderne et responsive pour la gestion des clients, comptes, transactions et employés.

## 🚀 Fonctionnalités

### Gestion des Utilisateurs
- **Authentification sécurisée** avec rôles (Admin, Employé, Client)
- **Inscription et connexion** par email
- **Gestion des profils** avec informations personnelles

### Gestion des Clients
- **CRUD complet** des clients
- **Profils détaillés** avec informations financières
- **Historique des comptes** et transactions

### Gestion des Comptes
- **Types de comptes multiples** : Épargne, Courant, Dépôt à Terme, Professionnel
- **Gestion des soldes** et intérêts
- **Statuts des comptes** : Actif, Inactif, Bloqué, Fermé

### Transactions Financières
- **Dépôts et retraits** sécurisés
- **Virements** entre comptes
- **Historique complet** des transactions
- **Reçus PDF** automatiques

### Gestion des Prêts
- **Demandes de prêt** en ligne
- **Workflow d'approbation** par les administrateurs
- **Calcul automatique** des mensualités
- **Suivi des remboursements**

### Système de Notifications
- **Alertes en temps réel** pour les activités importantes
- **Notifications par email** (configurables)
- **Historique des notifications**

### Interface d'Administration
- **Tableaux de bord** avec statistiques en temps réel
- **Gestion des employés** et permissions
- **Rapports et analyses** financières

## 🛠️ Technologies Utilisées

- **Backend** : Django 4.2+
- **Base de données** : MySQL (SQLite en développement)
- **Frontend** : HTML5, Bootstrap 5, Font Awesome
- **PDF** : ReportLab
- **Formulaires** : Django Crispy Forms
- **Authentification** : Django Auth avec modèle personnalisé

## 📋 Prérequis

- Python 3.8+
- MySQL Server (ou SQLite pour le développement)
- pip (gestionnaire de paquets Python)

## 🚀 Installation et Configuration

### 1. Clonage du projet
```bash
git clone <repository-url>
cd gash_bank
```

### 2. Installation des dépendances
```bash
pip install -r requirements.txt
```

### 3. Configuration de la base de données

#### Option A : MySQL (Production)
```bash
# Créer une base de données MySQL
mysql -u root -p
CREATE DATABASE bank_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Modifier `bank_project/settings.py` :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'bank_db',
        'USER': 'votre_utilisateur',
        'PASSWORD': 'votre_mot_de_passe',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

#### Option B : SQLite (Développement)
Aucune configuration supplémentaire nécessaire - SQLite est utilisé par défaut.

### 4. Migrations de base de données
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Création d'un superutilisateur
```bash
python manage.py createsuperuser
```

### 6. Collecte des fichiers statiques
```bash
python manage.py collectstatic
```

### 7. Lancement du serveur
```bash
python manage.py runserver
```

Accéder à l'application : http://127.0.0.1:8000/

## 👥 Comptes de Test

### Administrateur
- **Email** : admin@luciferbank.com
- **Mot de passe** : admin123
- **Rôle** : Administrateur complet

### Employé
- **Email** : employee@luciferbank.com
- **Mot de passe** : employee123
- **Rôle** : Employé de banque

### Client
- **Email** : customer@luciferbank.com
- **Mot de passe** : customer123
- **Rôle** : Client bancaire

## 📁 Structure du Projet

```
gash_bank/
├── bank_project/              # Configuration Django
│   ├── __init__.py
│   ├── settings.py           # Paramètres principaux
│   ├── urls.py               # URLs du projet
│   ├── wsgi.py
│   └── asgi.py
├── bank_app/                 # Application principale
│   ├── migrations/           # Migrations de base de données
│   ├── static/               # Fichiers statiques
│   │   ├── css/
│   │   └── js/
│   ├── templates/            # Templates HTML
│   │   ├── base.html
│   │   ├── registration/
│   │   ├── dashboard/
│   │   ├── customers/
│   │   ├── accounts/
│   │   ├── transactions/
│   │   ├── employees/
│   │   ├── loans/
│   │   └── notifications/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py              # Formulaires Django
│   ├── models.py             # Modèles de données
│   ├── urls.py               # URLs de l'application
│   └── views.py              # Logique métier
├── docs/                     # Documentation
├── manage.py                 # Script de gestion Django
├── requirements.txt          # Dépendances Python
├── README.md                 # Documentation
└── TODO.md                   # Liste des tâches
```

## 🗄️ Modèles de Données

### User (Utilisateur)
- Authentification personnalisée avec rôles
- Informations personnelles et de contact

### Customer (Client)
- Profil client lié à l'utilisateur
- Informations financières et d'identification

### Account (Compte)
- Comptes bancaires avec différents types
- Gestion des soldes et statuts

### Transaction (Transaction)
- Enregistrement de toutes les opérations financières
- Historique complet avec métadonnées

### Employee (Employé)
- Gestion du personnel bancaire
- Informations professionnelles

### Loan (Prêt)
- Gestion des demandes et approbations de prêts
- Calcul automatique des mensualités

### Notification (Notification)
- Système de notifications pour les utilisateurs
- Historique des alertes

## 🔐 Sécurité

- **Authentification par email** au lieu du nom d'utilisateur
- **Hachage des mots de passe** avec PBKDF2
- **Permissions basées sur les rôles** (Admin, Employé, Client)
- **Protection CSRF** sur tous les formulaires
- **Validation des données** côté serveur
- **Sessions sécurisées** avec expiration

## 🎨 Interface Utilisateur

- **Design responsive** avec Bootstrap 5
- **Thème bancaire professionnel** avec couleurs adaptées
- **Navigation intuitive** avec menu contextuel
- **Tableaux de bord** avec statistiques visuelles
- **Formulaires optimisés** pour l'expérience utilisateur
- **Messages de feedback** pour les actions utilisateur

## 📊 Fonctionnalités Avancées

### Génération de PDF
- **Reçus de transaction** automatiques
- **Relevés de compte** périodiques
- **Documents officiels** avec en-tête personnalisé

### Recherche et Filtrage
- **Recherche en temps réel** dans les listes
- **Filtres avancés** par date, type, statut
- **Pagination** pour les grandes listes

### Notifications
- **Alertes automatiques** pour les transactions importantes
- **Notifications push** dans l'interface
- **Historique consultable** des notifications

## 🧪 Tests

### Tests d'Authentification
```bash
# Test de connexion avec différents rôles
python manage.py test bank_app.tests.test_auth
```

### Tests de Transactions
```bash
# Test des opérations financières
python manage.py test bank_app.tests.test_transactions
```

### Tests CRUD
```bash
# Test des opérations de base de données
python manage.py test bank_app.tests.test_crud
```

## 🚀 Déploiement en Production

### Configuration Serveur
1. **Serveur Web** : Nginx + Gunicorn
2. **Base de données** : MySQL/PostgreSQL
3. **Cache** : Redis (optionnel)
4. **SSL** : Certificats Let's Encrypt

### Variables d'Environnement
```bash
export DJANGO_SETTINGS_MODULE=bank_project.settings.production
export DATABASE_URL=mysql://user:password@host:port/database
export SECRET_KEY=your-secret-key-here
export EMAIL_HOST=smtp.gmail.com
export EMAIL_HOST_USER=your-email@gmail.com
export EMAIL_HOST_PASSWORD=your-app-password
```

### Commandes de Déploiement
```bash
# Collecte des fichiers statiques
python manage.py collectstatic --noinput

# Migration de la base de données
python manage.py migrate

# Création du superutilisateur
echo "from bank_app.models import User; User.objects.create_superuser('admin@luciferbank.com', 'secure_password')" | python manage.py shell
```

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 📞 Support

Pour toute question ou problème :
- **Email** : support@luciferbank.com
- **Documentation** : [Wiki du projet](wiki/)
- **Issues** : [GitHub Issues](issues/)

## 🔄 Mises à Jour

### Version 1.0.0
- ✅ Système de gestion bancaire complet
- ✅ Interface responsive moderne
- ✅ Authentification multi-rôles
- ✅ Gestion complète des transactions
- ✅ Génération de PDF
- ✅ Système de notifications

### Roadmap
- 🔄 API REST pour applications mobiles
- 🔄 Intégration avec services de paiement externes
- 🔄 Module de reporting avancé
- 🔄 Application mobile native

---

**Développé avec ❤️ par l'équipe LUCIFER BANK**

