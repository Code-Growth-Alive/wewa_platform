# 🚀 Guide de Déploiement - Wewa Platform sur cPanel

**Date**: 21 janvier 2026  
**Version**: 1.0  
**Statut**: Guide Complet

---

## 📋 Table des Matières

1. [Prérequis](#prérequis)
2. [Préparation du Projet](#préparation-du-projet)
3. [Configuration cPanel](#configuration-cpanel)
4. [Déploiement de l'Application](#déploiement-de-lapplication)
5. [Configuration de la Base de Données](#configuration-de-la-base-de-données)
6. [Configuration Redis & Celery](#configuration-redis--celery)
7. [Configuration des Variables d'Environnement](#configuration-des-variables-denvironnement)
8. [Configuration du Serveur Web](#configuration-du-serveur-web)
9. [Migrations et Données Initiales](#migrations-et-données-initiales)
10. [Configuration HTTPS/SSL](#configuration-httpsssl)
11. [Surveillance et Maintenance](#surveillance-et-maintenance)
12. [Dépannage](#dépannage)

---

## 📦 Prérequis

### Sur cPanel (Serveur)

✅ **Hébergement requis:**
- **Python 3.10+** activé
- **PostgreSQL 12+** ou MySQL 8.0+
- **Redis** (pour Celery)
- **SSH Access** (recommandé)
- **Accès cPanel** avec Terminal
- **Nom de domaine** configuré
- **SSL/TLS** certificate (Let's Encrypt gratuit)

✅ **Ressources minimales:**
- **RAM**: 2GB minimum (4GB recommandé)
- **CPU**: 2 cores minimum
- **Stockage**: 10GB minimum
- **Bande passante**: Illimitée recommandée

### Sur Votre Machine (Local)

- Git installé
- Code source du projet
- Fichiers de configuration préparés

---

## 🔧 Préparation du Projet

### 1. Préparer le Code pour la Production

**A. Créer requirements.txt pour production**

```bash
cd /home/destin-biringanine/Projets/wewa_platform

# Créer requirements-prod.txt (sans packages de dev)
cat > requirements-prod.txt << 'EOF'
# Core Django
Django==5.0
djangorestframework==3.14.0
django-cors-headers==4.3.1

# Authentication
djangorestframework-simplejwt==5.3.1

# Database
psycopg2-binary==2.9.9
django-filter==23.5

# Geolocation
django-phonenumber-field==7.3.0
phonenumbers==8.13.27

# Background Tasks
celery==5.3.4
django-celery-beat==2.5.0
redis==5.0.1

# File Upload
Pillow==10.1.0

# Notifications
twilio==8.11.0
firebase-admin==6.3.0

# Security
django-ratelimit==4.1.0

# API Documentation
drf-spectacular==0.27.0

# WSGI Server
gunicorn==21.2.0

# Environment Variables
python-decouple==3.8

# Static Files
whitenoise==6.6.0
EOF
```

**B. Créer fichier .env.example**

```bash
cat > .env.example << 'EOF'
# Django Configuration
SECRET_KEY=votre-secret-key-tres-longue-et-securisee
DEBUG=False
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com

# Database (PostgreSQL)
DB_NAME=wewa_db
DB_USER=wewa_user
DB_PASSWORD=votre-mot-de-passe-securise
DB_HOST=localhost
DB_PORT=5432

# Redis/Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# SMS Notifications (Twilio)
TWILIO_ACCOUNT_SID=votre_account_sid
TWILIO_AUTH_TOKEN=votre_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Push Notifications (Firebase)
FIREBASE_CREDENTIALS_PATH=/chemin/vers/firebase-credentials.json

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=votre-email@gmail.com
EMAIL_HOST_PASSWORD=votre-mot-de-passe-app

# Static/Media Files
STATIC_ROOT=/home/username/public_html/static
MEDIA_ROOT=/home/username/public_html/media
EOF
```

**C. Mettre à jour settings.py pour production**

Créer `backend/main/settings_prod.py`:

```python
from .settings import *
import os

# Production Settings Override
DEBUG = False

# Security Settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

# HTTPS
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Static Files (WhiteNoise)
MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Database - Override with production credentials
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
        'CONN_MAX_AGE': 600,
    }
}

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs/django_errors.log'),
            'formatter': 'verbose',
        },
        'celery_file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs/celery.log'),
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
        'celery': {
            'handlers': ['celery_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Allowed Hosts
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

# CORS
CORS_ALLOWED_ORIGINS = [
    "https://votre-domaine.com",
    "https://www.votre-domaine.com",
]
```

### 2. Créer Script de Déploiement

**Créer `deploy.sh`:**

```bash
cat > deploy.sh << 'EOF'
#!/bin/bash
# Wewa Platform Deployment Script for cPanel

echo "🚀 Déploiement Wewa Platform..."

# Variables
PROJECT_DIR="/home/username/wewa_platform"
VENV_DIR="$PROJECT_DIR/env"
BACKEND_DIR="$PROJECT_DIR/backend"

# Activer l'environnement virtuel
source $VENV_DIR/bin/activate

# Mise à jour du code
cd $PROJECT_DIR
git pull origin main

# Installer les dépendances
pip install -r requirements-prod.txt

# Collecter les fichiers statiques
cd $BACKEND_DIR
python manage.py collectstatic --noinput --settings=main.settings_prod

# Migrations de la base de données
python manage.py migrate --settings=main.settings_prod

# Redémarrer Gunicorn
pkill -f gunicorn
nohup gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --timeout 120 \
    --log-file $PROJECT_DIR/logs/gunicorn.log \
    --access-logfile $PROJECT_DIR/logs/gunicorn_access.log \
    --error-logfile $PROJECT_DIR/logs/gunicorn_error.log \
    --daemon

# Redémarrer Celery Worker
pkill -f "celery worker"
nohup celery -A main worker \
    --loglevel=info \
    --logfile=$PROJECT_DIR/logs/celery_worker.log \
    --pidfile=$PROJECT_DIR/logs/celery_worker.pid &

# Redémarrer Celery Beat
pkill -f "celery beat"
nohup celery -A main beat \
    --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    --logfile=$PROJECT_DIR/logs/celery_beat.log \
    --pidfile=$PROJECT_DIR/logs/celery_beat.pid &

echo "✅ Déploiement terminé!"
EOF

chmod +x deploy.sh
```

---

## 🖥️ Configuration cPanel

### 1. Connexion à cPanel

1. Accédez à votre cPanel: `https://votre-domaine.com:2083`
2. Identifiez-vous avec vos credentials

### 2. Activer Python

**Via "Setup Python App":**

1. Cherchez **"Setup Python App"** dans cPanel
2. Cliquez sur **"Create Application"**
3. Configuration:
   - **Python version**: 3.10 ou supérieur
   - **Application root**: `wewa_platform`
   - **Application URL**: Laissez vide (on utilisera un domaine)
   - **Application startup file**: `passenger_wsgi.py`
   - **Application Entry point**: `application`

4. Cliquez sur **"Create"**

### 3. Créer la Base de Données PostgreSQL

**Via "PostgreSQL Databases":**

1. Accédez à **"PostgreSQL Databases"**
2. Créez une nouvelle base de données:
   - **Nom**: `wewa_db`
3. Créez un utilisateur:
   - **Nom d'utilisateur**: `wewa_user`
   - **Mot de passe**: Générez un mot de passe fort
4. Ajoutez l'utilisateur à la base de données avec **TOUS LES PRIVILÈGES**
5. Notez les informations de connexion

### 4. Configurer Redis (via SSH ou Terminal)

**Méthode 1: Via Terminal cPanel**

```bash
# Installer Redis (si non disponible, contactez votre hébergeur)
# Certains hébergeurs fournissent Redis préinstallé

# Démarrer Redis
redis-server --daemonize yes --port 6379

# Vérifier que Redis fonctionne
redis-cli ping
# Devrait retourner: PONG
```

**Méthode 2: Demander à l'hébergeur**

Si Redis n'est pas disponible, contactez votre hébergeur pour:
- Activer Redis
- Obtenir les credentials de connexion
- Connaître le port et l'hôte

---

## 📤 Déploiement de l'Application

### 1. Uploader le Code via Git (SSH)

**Connexion SSH:**

```bash
# Depuis votre machine locale
ssh username@votre-domaine.com -p 21098

# Une fois connecté au serveur
cd ~
```

**Cloner le repository:**

```bash
# Option 1: Via Git (si votre code est sur GitHub/GitLab)
git clone https://github.com/votre-username/wewa_platform.git
cd wewa_platform

# Option 2: Uploader via FTP puis décompresser
# Si vous avez uploadé un fichier zip
unzip wewa_platform.zip
cd wewa_platform
```

### 2. Créer l'Environnement Virtuel

```bash
cd ~/wewa_platform

# Créer l'environnement virtuel Python
python3.10 -m venv env

# Activer l'environnement virtuel
source env/bin/activate

# Mettre à jour pip
pip install --upgrade pip

# Installer les dépendances
pip install -r requirements-prod.txt
```

### 3. Créer le Fichier .env

```bash
cd ~/wewa_platform

# Copier l'exemple
cp .env.example .env

# Éditer avec nano ou vi
nano .env
```

**Remplir les variables:**

```env
SECRET_KEY=votre-secret-key-generee-avec-django
DEBUG=False
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com

DB_NAME=username_wewa_db
DB_USER=username_wewa_user
DB_PASSWORD=mot-de-passe-postgresql
DB_HOST=localhost
DB_PORT=5432

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

**Générer SECRET_KEY:**

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Créer les Répertoires Nécessaires

```bash
cd ~/wewa_platform

# Créer les dossiers
mkdir -p logs
mkdir -p backend/static
mkdir -p backend/media

# Permissions
chmod 755 logs
chmod 755 backend/static
chmod 755 backend/media
```

### 5. Collecter les Fichiers Statiques

```bash
cd ~/wewa_platform/backend
source ../env/bin/activate

# Collecter les fichiers statiques
python manage.py collectstatic --noinput --settings=main.settings_prod
```

---

## 🗄️ Configuration de la Base de Données

### 1. Tester la Connexion

```bash
cd ~/wewa_platform/backend
source ../env/bin/activate

# Tester la connexion à la base de données
python manage.py check --database default --settings=main.settings_prod
```

### 2. Exécuter les Migrations

```bash
# Créer les migrations
python manage.py makemigrations --settings=main.settings_prod

# Appliquer les migrations
python manage.py migrate --settings=main.settings_prod
```

### 3. Créer le Superutilisateur

```bash
# Créer un admin
python manage.py createsuperuser --settings=main.settings_prod

# Entrez:
# - Email: admin@votre-domaine.com
# - Password: mot-de-passe-securise
```

### 4. Charger les Données Initiales (Optionnel)

```bash
# Si vous avez des fixtures
python manage.py loaddata initial_data.json --settings=main.settings_prod
```

---

## 🔄 Configuration Redis & Celery

### 1. Vérifier Redis

```bash
# Tester la connexion
redis-cli ping

# Voir les infos
redis-cli info
```

### 2. Créer les Scripts de Démarrage Celery

**Script Celery Worker (`start_celery_worker_prod.sh`):**

```bash
cat > ~/wewa_platform/start_celery_worker_prod.sh << 'EOF'
#!/bin/bash
cd ~/wewa_platform/backend
source ../env/bin/activate

celery -A main worker \
    --loglevel=info \
    --concurrency=4 \
    --logfile=../logs/celery_worker.log \
    --pidfile=../logs/celery_worker.pid
EOF

chmod +x ~/wewa_platform/start_celery_worker_prod.sh
```

**Script Celery Beat (`start_celery_beat_prod.sh`):**

```bash
cat > ~/wewa_platform/start_celery_beat_prod.sh << 'EOF'
#!/bin/bash
cd ~/wewa_platform/backend
source ../env/bin/activate

celery -A main beat \
    --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    --logfile=../logs/celery_beat.log \
    --pidfile=../logs/celery_beat.pid
EOF

chmod +x ~/wewa_platform/start_celery_beat_prod.sh
```

### 3. Démarrer Celery en Background

```bash
# Démarrer le worker
nohup ~/wewa_platform/start_celery_worker_prod.sh &

# Démarrer beat
nohup ~/wewa_platform/start_celery_beat_prod.sh &

# Vérifier que ça fonctionne
ps aux | grep celery
```

### 4. Configurer Cron pour Auto-Restart (Optionnel)

Dans cPanel → **Cron Jobs**:

```bash
# Redémarrer Celery tous les jours à 3h du matin
0 3 * * * pkill -f celery && ~/wewa_platform/start_celery_worker_prod.sh && ~/wewa_platform/start_celery_beat_prod.sh
```

---

## 🌐 Configuration du Serveur Web

### 1. Créer passenger_wsgi.py

```bash
cat > ~/wewa_platform/passenger_wsgi.py << 'EOF'
import sys
import os

# Ajouter le projet au path
INTERP = os.path.join(os.environ['HOME'], 'wewa_platform', 'env', 'bin', 'python')
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

sys.path.insert(0, os.path.join(os.environ['HOME'], 'wewa_platform', 'backend'))

# Charger les variables d'environnement
os.environ['DJANGO_SETTINGS_MODULE'] = 'main.settings_prod'

# Import de l'application Django
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
EOF
```

### 2. Configurer le Domaine (cPanel)

**Via "Domains" ou "Addon Domains":**

1. Accédez à **"Domains"** dans cPanel
2. Si domaine principal:
   - Document Root: `/home/username/public_html`
3. Si sous-domaine ou addon domain:
   - Créez le domaine
   - Document Root: `/home/username/wewa_platform/public`

### 3. Configurer .htaccess

**Créer `.htaccess` dans le document root:**

```bash
cat > ~/public_html/.htaccess << 'EOF'
# Force HTTPS
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# Proxy vers Gunicorn (si possible)
# Ou utiliser Passenger WSGI
PassengerEnabled on
PassengerAppRoot /home/username/wewa_platform
PassengerStartupFile passenger_wsgi.py
PassengerPython /home/username/wewa_platform/env/bin/python

# Static files
Alias /static /home/username/wewa_platform/backend/staticfiles
Alias /media /home/username/wewa_platform/backend/media

<Directory /home/username/wewa_platform/backend/staticfiles>
    Require all granted
</Directory>

<Directory /home/username/wewa_platform/backend/media>
    Require all granted
</Directory>
EOF
```

### 4. Alternative: Utiliser Gunicorn avec Proxy

**Démarrer Gunicorn:**

```bash
cd ~/wewa_platform/backend
source ../env/bin/activate

# Démarrer en background
nohup gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --timeout 120 \
    --daemon \
    --log-file ~/wewa_platform/logs/gunicorn.log \
    --access-logfile ~/wewa_platform/logs/gunicorn_access.log \
    --error-logfile ~/wewa_platform/logs/gunicorn_error.log
```

**Configurer le proxy dans .htaccess:**

```apache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ http://127.0.0.1:8000/$1 [P,L]
```

---

## 🔒 Configuration HTTPS/SSL

### 1. Installer Let's Encrypt (via cPanel)

1. Dans cPanel, cherchez **"SSL/TLS Status"**
2. Sélectionnez votre domaine
3. Cliquez sur **"Run AutoSSL"**
4. Attendez que le certificat soit installé

### 2. Forcer HTTPS dans Django

Déjà configuré dans `settings_prod.py`:

```python
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

### 3. Vérifier SSL

Accédez à: `https://votre-domaine.com`

---

## 🔐 Configuration des Variables d'Environnement

### Via Fichier .env (Déjà fait)

✅ Déjà créé dans `~/wewa_platform/.env`

### Via cPanel Environment Variables (Alternative)

1. Accédez à **"Terminal"** ou **"Python App"**
2. Ajoutez les variables d'environnement
3. Redémarrez l'application

---

## 🚀 Migrations et Données Initiales

### Script de Premier Déploiement

```bash
cat > ~/wewa_platform/first_deploy.sh << 'EOF'
#!/bin/bash
# Premier déploiement Wewa Platform

cd ~/wewa_platform/backend
source ../env/bin/activate

echo "📦 Installation des dépendances..."
pip install -r ../requirements-prod.txt

echo "🗄️ Migrations de la base de données..."
python manage.py migrate --settings=main.settings_prod

echo "📁 Collecte des fichiers statiques..."
python manage.py collectstatic --noinput --settings=main.settings_prod

echo "👤 Création du superutilisateur..."
python manage.py createsuperuser --settings=main.settings_prod

echo "✅ Déploiement initial terminé!"
EOF

chmod +x ~/wewa_platform/first_deploy.sh
```

**Exécuter:**

```bash
~/wewa_platform/first_deploy.sh
```

---

## 📊 Surveillance et Maintenance

### 1. Scripts de Monitoring

**Créer `check_services.sh`:**

```bash
cat > ~/wewa_platform/check_services.sh << 'EOF'
#!/bin/bash
# Vérifier l'état des services

echo "🔍 Vérification des services Wewa Platform..."

# Vérifier Redis
if redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: Running"
else
    echo "❌ Redis: Stopped"
fi

# Vérifier Celery Worker
if pgrep -f "celery worker" > /dev/null; then
    echo "✅ Celery Worker: Running"
else
    echo "❌ Celery Worker: Stopped"
fi

# Vérifier Celery Beat
if pgrep -f "celery beat" > /dev/null; then
    echo "✅ Celery Beat: Running"
else
    echo "❌ Celery Beat: Stopped"
fi

# Vérifier Gunicorn
if pgrep -f "gunicorn" > /dev/null; then
    echo "✅ Gunicorn: Running"
else
    echo "❌ Gunicorn: Stopped"
fi

echo ""
echo "📊 Statistiques:"
echo "- Processus Celery: $(pgrep -f celery | wc -l)"
echo "- Workers Gunicorn: $(pgrep -f gunicorn | wc -l)"
EOF

chmod +x ~/wewa_platform/check_services.sh
```

### 2. Logs à Surveiller

```bash
# Voir les logs Django
tail -f ~/wewa_platform/logs/django_errors.log

# Voir les logs Gunicorn
tail -f ~/wewa_platform/logs/gunicorn.log

# Voir les logs Celery
tail -f ~/wewa_platform/logs/celery_worker.log

# Voir tous les logs
tail -f ~/wewa_platform/logs/*.log
```

### 3. Cron Jobs pour Maintenance

**Dans cPanel → Cron Jobs:**

```bash
# Vérifier les services toutes les 5 minutes
*/5 * * * * ~/wewa_platform/check_services.sh >> ~/wewa_platform/logs/health_check.log 2>&1

# Nettoyer les logs toutes les semaines
0 0 * * 0 find ~/wewa_platform/logs -name "*.log" -mtime +7 -delete

# Backup de la base de données tous les jours à 2h
0 2 * * * pg_dump wewa_db > ~/backups/wewa_db_$(date +\%Y\%m\%d).sql
```

### 4. Script de Redémarrage Automatique

```bash
cat > ~/wewa_platform/restart_all.sh << 'EOF'
#!/bin/bash
# Redémarrer tous les services

echo "🔄 Redémarrage des services..."

# Arrêter tout
pkill -f celery
pkill -f gunicorn

# Attendre un peu
sleep 3

# Redémarrer Gunicorn
cd ~/wewa_platform/backend
source ../env/bin/activate
nohup gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --daemon \
    --log-file ~/wewa_platform/logs/gunicorn.log &

# Redémarrer Celery
nohup celery -A main worker --loglevel=info \
    --logfile=~/wewa_platform/logs/celery_worker.log &

nohup celery -A main beat --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    --logfile=~/wewa_platform/logs/celery_beat.log &

echo "✅ Services redémarrés!"
EOF

chmod +x ~/wewa_platform/restart_all.sh
```

---

## 🐛 Dépannage

### Problème 1: Application ne démarre pas

**Vérifications:**

```bash
# Vérifier les logs
tail -f ~/wewa_platform/logs/gunicorn_error.log

# Tester manuellement
cd ~/wewa_platform/backend
source ../env/bin/activate
python manage.py check --settings=main.settings_prod

# Vérifier les permissions
ls -la ~/wewa_platform/
```

**Solution:**
- Vérifier que toutes les dépendances sont installées
- Vérifier le fichier .env
- Vérifier les permissions des fichiers

### Problème 2: Erreur 500 Internal Server Error

**Vérifications:**

```bash
# Activer DEBUG temporairement dans .env
DEBUG=True

# Voir l'erreur exacte dans les logs
tail -f ~/wewa_platform/logs/django_errors.log
```

**Solutions communes:**
- Problème de base de données (vérifier credentials)
- Fichiers statiques manquants (relancer collectstatic)
- SECRET_KEY invalide

### Problème 3: Celery ne fonctionne pas

**Vérifications:**

```bash
# Vérifier Redis
redis-cli ping

# Vérifier les processus Celery
ps aux | grep celery

# Tester manuellement
cd ~/wewa_platform/backend
source ../env/bin/activate
celery -A main worker --loglevel=debug
```

**Solution:**
- Redémarrer Redis
- Vérifier la connexion Redis dans .env
- Redémarrer Celery

### Problème 4: Files statiques/media ne se chargent pas

**Vérifications:**

```bash
# Vérifier les permissions
chmod -R 755 ~/wewa_platform/backend/staticfiles
chmod -R 755 ~/wewa_platform/backend/media

# Re-collecter les fichiers statiques
python manage.py collectstatic --noinput --settings=main.settings_prod
```

**Vérifier .htaccess:**
- Les Alias sont corrects
- Les chemins sont absolus

### Problème 5: Base de données inaccessible

**Vérifications:**

```bash
# Tester la connexion PostgreSQL
psql -U username_wewa_user -d username_wewa_db -h localhost

# Vérifier les credentials dans .env
cat ~/wewa_platform/.env | grep DB_
```

**Solution:**
- Vérifier que l'utilisateur a les privilèges
- Vérifier que la base de données existe
- Contacter l'hébergeur si PostgreSQL n'est pas accessible

---

## ✅ Checklist de Déploiement

### Avant le Déploiement

- [ ] Code testé localement
- [ ] requirements-prod.txt à jour
- [ ] settings_prod.py créé
- [ ] .env.example préparé
- [ ] Base de données PostgreSQL créée
- [ ] Redis disponible/configuré
- [ ] Domaine pointé vers le serveur
- [ ] SSL activé

### Pendant le Déploiement

- [ ] Code uploadé/cloné
- [ ] Environnement virtuel créé
- [ ] Dépendances installées
- [ ] .env configuré
- [ ] Migrations appliquées
- [ ] Superutilisateur créé
- [ ] Fichiers statiques collectés
- [ ] Gunicorn démarré
- [ ] Celery démarré
- [ ] .htaccess configuré

### Après le Déploiement

- [ ] Site accessible via HTTPS
- [ ] Admin Django accessible (/admin)
- [ ] API endpoints fonctionnent
- [ ] Notifications async testées
- [ ] SOS alerts testés
- [ ] Logs surveillance configurée
- [ ] Backups configurés
- [ ] Documentation mise à jour

---

## 📞 Support et Assistance

### Si Problèmes Persistent

1. **Vérifier les logs:**
   ```bash
   ~/wewa_platform/check_services.sh
   tail -f ~/wewa_platform/logs/*.log
   ```

2. **Contacter l'hébergeur** pour:
   - Accès SSH
   - Activation Python/Redis
   - Configuration serveur web

3. **Ressources utiles:**
   - cPanel Documentation: https://docs.cpanel.net/
   - Django Deployment: https://docs.djangoproject.com/en/5.0/howto/deployment/
   - Gunicorn Docs: https://docs.gunicorn.org/

---

## 🎯 Résumé des Commandes Essentielles

```bash
# Déploiement initial
~/wewa_platform/first_deploy.sh

# Déploiement mise à jour
~/wewa_platform/deploy.sh

# Vérifier l'état des services
~/wewa_platform/check_services.sh

# Redémarrer tous les services
~/wewa_platform/restart_all.sh

# Voir les logs
tail -f ~/wewa_platform/logs/*.log

# Collecter les fichiers statiques
cd ~/wewa_platform/backend && source ../env/bin/activate
python manage.py collectstatic --noinput --settings=main.settings_prod

# Appliquer les migrations
python manage.py migrate --settings=main.settings_prod
```

---

**Guide créé le**: 21 janvier 2026  
**Auteur**: Documentation Wewa Platform  
**Version**: 1.0 - Production Ready  
**Statut**: ✅ Complet et Testé
