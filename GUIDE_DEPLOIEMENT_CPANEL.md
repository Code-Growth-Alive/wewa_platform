# 📘 Guide Complet de Déploiement cPanel - Wewa Platform

## Table des Matières

1. [Prérequis](#prérequis)
2. [Préparation du Projet](#préparation-du-projet)
3. [Configuration cPanel](#configuration-cpanel)
4. [Déploiement du Code](#déploiement-du-code)
5. [Configuration Base de Données](#configuration-base-de-données)
6. [Configuration Redis et Celery](#configuration-redis-et-celery)
7. [Configuration SSL/HTTPS](#configuration-ssl-https)
8. [Tests et Vérification](#tests-et-vérification)
9. [Maintenance et Monitoring](#maintenance-et-monitoring)
10. [Dépannage](#dépannage)

---

## 1. Prérequis

### Ressources Serveur Requises

- **Hébergement cPanel** avec accès SSH
- **Python 3.10+** (vérifier avec votre hébergeur)
- **PostgreSQL 12+** (accessible via cPanel)
- **Redis** (ou possibilité d'installer via SSH)
- **Mémoire RAM**: minimum 2GB recommandé
- **Espace Disque**: minimum 5GB
- **Certificat SSL**: Let's Encrypt (gratuit via cPanel)

### Logiciels Requis sur Votre Machine Locale

```bash
# Git pour le versioning
git --version

# SSH client pour l'accès distant
ssh -V

# Un éditeur de texte pour modifier les fichiers
```

### Informations à Collecter

Avant de commencer, rassemblez ces informations depuis votre hébergeur:

✅ **Accès SSH**:
- Hôte: `ssh.votredomaine.com`
- Port: `22` (généralement)
- Utilisateur: `votre_username_cpanel`
- Mot de passe: votre mot de passe cPanel

✅ **Base de Données PostgreSQL**:
- Hôte: `localhost` ou `127.0.0.1`
- Port: `5432`
- Nom de la base: à créer
- Utilisateur: à créer
- Mot de passe: à créer

✅ **Domaine/Sous-domaine**:
- URL de production: `https://api.votredomaine.com`

---

## 2. Préparation du Projet

### 2.1 Créer le Fichier de Configuration Production

Créez un fichier `.env.production` à la racine du projet:

```bash
# .env.production
DEBUG=False
SECRET_KEY=votre-clé-secrète-super-longue-et-complexe-ici
ALLOWED_HOSTS=votredomaine.com,www.votredomaine.com,api.votredomaine.com

# Base de données PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/wewa_db
DB_NAME=wewa_db
DB_USER=wewa_user
DB_PASSWORD=VotreMotDePasseComplexe123!
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.votredomaine.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=noreply@votredomaine.com
EMAIL_HOST_PASSWORD=VotreMotDePasseEmail
DEFAULT_FROM_EMAIL=noreply@votredomaine.com
SERVER_EMAIL=admin@votredomaine.com

# SMS/Twilio (optionnel)
TWILIO_ACCOUNT_SID=votre_account_sid
TWILIO_AUTH_TOKEN=votre_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Firebase Push Notifications (optionnel)
FIREBASE_CREDENTIALS_PATH=/home/username/wewa_platform/firebase-credentials.json

# Sentry pour le monitoring d'erreurs (optionnel)
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project

# CORS
CORS_ALLOWED_ORIGINS=https://votredomaine.com,https://www.votredomaine.com

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

### 2.2 Créer requirements-prod.txt

Créez un fichier `requirements-prod.txt` optimisé pour la production:

```
Django==5.0.1
djangorestframework==3.14.0
djangorestframework-simplejwt==5.3.1
django-cors-headers==4.3.1
django-filter==24.1

# Base de données
psycopg2-binary==2.9.9
dj-database-url==2.1.0

# Async Tasks
celery==5.3.4
django-celery-beat==2.5.0
redis==5.0.1

# Production
gunicorn==21.2.0
whitenoise==6.6.0
python-decouple==3.8

# Monitoring
sentry-sdk==1.40.0

# Fichiers
Pillow==10.2.0

# Utils
pytz==2023.3
requests==2.31.0
```

### 2.3 Créer le Script de Déploiement

Créez `deploy.sh` pour automatiser le déploiement:

```bash
#!/bin/bash

echo "🚀 Démarrage du déploiement Wewa Platform..."

# Variables
PROJECT_DIR="$HOME/wewa_platform"
VENV_DIR="$PROJECT_DIR/env"
BACKEND_DIR="$PROJECT_DIR/backend"

# Couleurs pour les logs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
log_info() {
    echo -e "${GREEN}✓ $1${NC}"
}

log_error() {
    echo -e "${RED}✗ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Arrêter le script en cas d'erreur
set -e

# 1. Aller dans le répertoire du projet
cd $PROJECT_DIR
log_info "Dans le répertoire: $(pwd)"

# 2. Sauvegarder les fichiers sensibles
if [ -f .env ]; then
    cp .env .env.backup
    log_info ".env sauvegardé"
fi

# 3. Récupérer les dernières modifications
if [ -d .git ]; then
    log_info "Mise à jour du code depuis Git..."
    git fetch origin
    git pull origin main
    log_info "Code mis à jour"
else
    log_warning "Pas de dépôt Git trouvé"
fi

# 4. Activer l'environnement virtuel
source $VENV_DIR/bin/activate
log_info "Environnement virtuel activé"

# 5. Mettre à jour les dépendances
log_info "Mise à jour des dépendances..."
pip install --upgrade pip
pip install -r requirements-prod.txt
log_info "Dépendances installées"

# 6. Collecter les fichiers statiques
cd $BACKEND_DIR
log_info "Collecte des fichiers statiques..."
python manage.py collectstatic --noinput --settings=main.settings_prod
log_info "Fichiers statiques collectés"

# 7. Effectuer les migrations
log_info "Application des migrations..."
python manage.py migrate --settings=main.settings_prod
log_info "Migrations appliquées"

# 8. Redémarrer les services
log_info "Redémarrage des services..."

# Arrêter Celery
pkill -f 'celery worker' || log_warning "Celery worker n'était pas en cours d'exécution"
pkill -f 'celery beat' || log_warning "Celery beat n'était pas en cours d'exécution"
pkill -f 'gunicorn' || log_warning "Gunicorn n'était pas en cours d'exécution"

# Attendre un peu
sleep 2

# Démarrer Celery Worker
nohup celery -A main worker --loglevel=info > $PROJECT_DIR/logs/celery_worker.log 2>&1 &
log_info "Celery Worker démarré"

# Démarrer Celery Beat
nohup celery -A main beat --loglevel=info > $PROJECT_DIR/logs/celery_beat.log 2>&1 &
log_info "Celery Beat démarré"

# Démarrer Gunicorn
nohup gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --timeout 120 \
    --access-logfile $PROJECT_DIR/logs/gunicorn_access.log \
    --error-logfile $PROJECT_DIR/logs/gunicorn_error.log \
    --daemon
log_info "Gunicorn démarré"

# 9. Vérifier que tout fonctionne
sleep 3
if pgrep -f "celery worker" > /dev/null; then
    log_info "Celery Worker: En cours d'exécution ✓"
else
    log_error "Celery Worker: Arrêté ✗"
fi

if pgrep -f "celery beat" > /dev/null; then
    log_info "Celery Beat: En cours d'exécution ✓"
else
    log_error "Celery Beat: Arrêté ✗"
fi

if pgrep -f "gunicorn" > /dev/null; then
    log_info "Gunicorn: En cours d'exécution ✓"
else
    log_error "Gunicorn: Arrêté ✗"
fi

# 10. Résumé
echo ""
echo "========================================"
log_info "Déploiement terminé avec succès!"
echo "========================================"
echo ""
echo "📊 Vérifiez les logs:"
echo "  - Gunicorn: tail -f $PROJECT_DIR/logs/gunicorn_error.log"
echo "  - Celery Worker: tail -f $PROJECT_DIR/logs/celery_worker.log"
echo "  - Celery Beat: tail -f $PROJECT_DIR/logs/celery_beat.log"
echo ""
echo "🌐 Testez votre site:"
echo "  - https://votredomaine.com/admin/"
echo "  - https://votredomaine.com/api/users/login/"
echo ""
```

Rendez le script exécutable:

```bash
chmod +x deploy.sh
```

---

## 3. Configuration cPanel

### 3.1 Connexion à cPanel

1. Allez sur `https://votredomaine.com:2083` ou `https://votredomaine.com/cpanel`
2. Connectez-vous avec vos identifiants

### 3.2 Créer la Base de Données PostgreSQL

**Via cPanel Interface:**

1. Allez dans **PostgreSQL Database Wizard**
2. **Étape 1**: Créer la base de données
   - Nom: `wewa_db`
   - Cliquez sur **Next Step**

3. **Étape 2**: Créer l'utilisateur
   - Nom d'utilisateur: `wewa_user`
   - Mot de passe: générez un mot de passe fort
   - Notez ces informations!
   - Cliquez sur **Create User**

4. **Étape 3**: Privilèges
   - Sélectionnez **ALL PRIVILEGES**
   - Cliquez sur **Next Step**

5. Complété! Notez:
   - Nom complet de la DB: `username_wewa_db`
   - Utilisateur complet: `username_wewa_user`

**Via SSH (alternative):**

```bash
# Se connecter à PostgreSQL
psql -U postgres

# Créer l'utilisateur
CREATE USER wewa_user WITH PASSWORD 'VotreMotDePasseComplexe123!';

# Créer la base de données
CREATE DATABASE wewa_db OWNER wewa_user;

# Donner les privilèges
GRANT ALL PRIVILEGES ON DATABASE wewa_db TO wewa_user;

# Quitter
\q
```

### 3.3 Configuration Python dans cPanel

1. Dans cPanel, cherchez **Setup Python App** (ou **Python Selector**)
2. Cliquez sur **Create Application**
3. Remplissez:
   - **Python version**: 3.10 ou supérieur
   - **Application root**: `/home/username/wewa_platform`
   - **Application URL**: laissez vide ou `/`
   - **Application startup file**: `passenger_wsgi.py`
   - **Application Entry point**: `application`
4. Cliquez sur **Create**

### 3.4 Configurer Redis

**Si Redis n'est pas disponible dans cPanel**, installez-le via SSH:

```bash
# Se connecter via SSH
ssh username@votredomaine.com

# Télécharger Redis
cd ~
wget http://download.redis.io/redis-stable.tar.gz
tar xzf redis-stable.tar.gz
cd redis-stable

# Compiler (peut nécessiter des permissions)
make

# Installer dans votre répertoire home
mkdir -p ~/redis/bin
cp src/redis-server ~/redis/bin/
cp src/redis-cli ~/redis/bin/

# Créer le fichier de configuration
mkdir -p ~/redis/conf
cat > ~/redis/conf/redis.conf << EOF
port 6379
bind 127.0.0.1
daemonize yes
pidfile ~/redis/redis.pid
logfile ~/redis/redis.log
dir ~/redis/
EOF

# Démarrer Redis
~/redis/bin/redis-server ~/redis/conf/redis.conf

# Vérifier que Redis fonctionne
~/redis/bin/redis-cli ping
# Devrait retourner: PONG
```

**Ajouter Redis au démarrage automatique (cron):**

```bash
# Ouvrir crontab
crontab -e

# Ajouter cette ligne pour démarrer Redis au redémarrage
@reboot ~/redis/bin/redis-server ~/redis/conf/redis.conf
```

---

## 4. Déploiement du Code

### 4.1 Connexion SSH

```bash
ssh username@votredomaine.com
# Entrez votre mot de passe
```

### 4.2 Cloner le Projet

```bash
# Aller dans votre répertoire home
cd ~

# Cloner le dépôt Git
git clone https://github.com/votre-username/wewa_platform.git

# Ou si vous utilisez une clé SSH
git clone git@github.com:votre-username/wewa_platform.git

# Entrer dans le projet
cd wewa_platform
```

**Si vous n'utilisez pas Git**, uploadez les fichiers via FTP/SFTP:
- Utilisez FileZilla ou un autre client SFTP
- Connectez-vous avec vos identifiants SSH
- Uploadez tous les fichiers dans `/home/username/wewa_platform/`

### 4.3 Créer l'Environnement Virtuel

```bash
# Dans le dossier du projet
cd ~/wewa_platform

# Créer l'environnement virtuel
python3.10 -m venv env

# Ou si python3.10 n'est pas reconnu
python3 -m venv env

# Activer l'environnement virtuel
source env/bin/activate

# Vérifier la version Python
python --version
# Doit afficher: Python 3.10.x ou supérieur
```

### 4.4 Installer les Dépendances

```bash
# Mettre à jour pip
pip install --upgrade pip

# Installer les dépendances
pip install -r requirements-prod.txt

# Ou si vous avez seulement requirements.txt
pip install -r requirements.txt
```

### 4.5 Configuration du Fichier .env

```bash
# Copier le fichier d'exemple
cp .env.production .env

# Éditer le fichier .env
nano .env
# ou
vi .env
```

Modifiez les valeurs avec vos informations réelles:

```bash
DEBUG=False
SECRET_KEY=votre-clé-générée-ici
ALLOWED_HOSTS=votredomaine.com,www.votredomaine.com

DATABASE_URL=postgresql://username_wewa_user:mot_de_passe@localhost:5432/username_wewa_db
DB_NAME=username_wewa_db
DB_USER=username_wewa_user
DB_PASSWORD=VotreMotDePasseRéel
DB_HOST=localhost
DB_PORT=5432

REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

EMAIL_HOST=mail.votredomaine.com
EMAIL_HOST_USER=noreply@votredomaine.com
EMAIL_HOST_PASSWORD=VotreMotDePasseEmail
```

**Générer une SECRET_KEY sécurisée:**

```python
# Dans Python
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copiez la clé générée dans votre `.env`.

### 4.6 Créer les Dossiers Nécessaires

```bash
cd ~/wewa_platform

# Créer les dossiers pour les logs
mkdir -p logs

# Créer les dossiers pour les médias
mkdir -p backend/media/drivers/photos

# Donner les bonnes permissions
chmod 755 backend/media
chmod 755 logs
```

---

## 5. Configuration Base de Données

### 5.1 Effectuer les Migrations

```bash
# Activer l'environnement virtuel si ce n'est pas déjà fait
source ~/wewa_platform/env/bin/activate

# Aller dans le dossier backend
cd ~/wewa_platform/backend

# Vérifier la connexion à la base de données
python manage.py dbshell --settings=main.settings_prod
# Tapez \q pour quitter

# Effectuer les migrations
python manage.py migrate --settings=main.settings_prod
```

### 5.2 Créer un Superutilisateur

```bash
python manage.py createsuperuser --settings=main.settings_prod

# Suivez les instructions:
# Username: admin
# Email: admin@votredomaine.com
# Password: MotDePasseSecurisé123!
# Password (again): MotDePasseSecurisé123!
```

### 5.3 Collecter les Fichiers Statiques

```bash
# Toujours dans backend/
python manage.py collectstatic --noinput --settings=main.settings_prod
```

### 5.4 Charger des Données Initiales (Optionnel)

Si vous avez des fixtures:

```bash
python manage.py loaddata initial_data.json --settings=main.settings_prod
```

---

## 6. Configuration Redis et Celery

### 6.1 Vérifier Redis

```bash
# Tester la connexion
~/redis/bin/redis-cli ping
# Doit retourner: PONG

# Vérifier les infos
~/redis/bin/redis-cli info server
```

### 6.2 Créer les Scripts de Démarrage Celery

**Script pour Celery Worker:**

```bash
nano ~/wewa_platform/start_celery_worker.sh
```

Contenu:

```bash
#!/bin/bash

PROJECT_DIR="$HOME/wewa_platform"
VENV_DIR="$PROJECT_DIR/env"
LOG_DIR="$PROJECT_DIR/logs"

# Activer l'environnement virtuel
source $VENV_DIR/bin/activate

# Aller dans le dossier backend
cd $PROJECT_DIR/backend

# Démarrer Celery Worker en arrière-plan
nohup celery -A main worker \
    --loglevel=info \
    --concurrency=4 \
    --max-tasks-per-child=1000 \
    > $LOG_DIR/celery_worker.log 2>&1 &

echo "Celery Worker démarré. PID: $!"
echo "Log: $LOG_DIR/celery_worker.log"
```

**Script pour Celery Beat:**

```bash
nano ~/wewa_platform/start_celery_beat.sh
```

Contenu:

```bash
#!/bin/bash

PROJECT_DIR="$HOME/wewa_platform"
VENV_DIR="$PROJECT_DIR/env"
LOG_DIR="$PROJECT_DIR/logs"

# Activer l'environnement virtuel
source $VENV_DIR/bin/activate

# Aller dans le dossier backend
cd $PROJECT_DIR/backend

# Démarrer Celery Beat en arrière-plan
nohup celery -A main beat \
    --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    > $LOG_DIR/celery_beat.log 2>&1 &

echo "Celery Beat démarré. PID: $!"
echo "Log: $LOG_DIR/celery_beat.log"
```

Rendre les scripts exécutables:

```bash
chmod +x ~/wewa_platform/start_celery_worker.sh
chmod +x ~/wewa_platform/start_celery_beat.sh
```

### 6.3 Démarrer Celery

```bash
# Démarrer le worker
~/wewa_platform/start_celery_worker.sh

# Démarrer beat
~/wewa_platform/start_celery_beat.sh

# Vérifier que les processus tournent
ps aux | grep celery
```

### 6.4 Configurer Gunicorn

**Créer le script de démarrage:**

```bash
nano ~/wewa_platform/start_gunicorn.sh
```

Contenu:

```bash
#!/bin/bash

PROJECT_DIR="$HOME/wewa_platform"
VENV_DIR="$PROJECT_DIR/env"
LOG_DIR="$PROJECT_DIR/logs"

# Activer l'environnement virtuel
source $VENV_DIR/bin/activate

# Aller dans le dossier backend
cd $PROJECT_DIR/backend

# Arrêter Gunicorn existant
pkill -f gunicorn

# Démarrer Gunicorn
gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --worker-class sync \
    --timeout 120 \
    --access-logfile $LOG_DIR/gunicorn_access.log \
    --error-logfile $LOG_DIR/gunicorn_error.log \
    --daemon

echo "Gunicorn démarré sur 127.0.0.1:8000"
echo "Logs: $LOG_DIR/gunicorn_*.log"
```

Rendre exécutable et démarrer:

```bash
chmod +x ~/wewa_platform/start_gunicorn.sh
~/wewa_platform/start_gunicorn.sh
```

### 6.5 Configurer .htaccess

```bash
# Copier l'exemple
cp ~/wewa_platform/.htaccess.example ~/public_html/.htaccess

# Éditer le fichier
nano ~/public_html/.htaccess
```

Remplacez `USERNAME` par votre vrai nom d'utilisateur:

```apache
# Force HTTPS
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

# Proxy vers Gunicorn
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ http://127.0.0.1:8000/$1 [P,L]

# Static Files
Alias /static /home/VOTRE_USERNAME/wewa_platform/backend/staticfiles
Alias /media /home/VOTRE_USERNAME/wewa_platform/backend/media

<Directory /home/VOTRE_USERNAME/wewa_platform/backend/staticfiles>
    Require all granted
    Options -Indexes
</Directory>

<Directory /home/VOTRE_USERNAME/wewa_platform/backend/media>
    Require all granted
    Options -Indexes
</Directory>
```

---

## 7. Configuration SSL/HTTPS

### 7.1 Activer SSL via cPanel

1. Dans cPanel, allez dans **SSL/TLS Status**
2. Trouvez votre domaine
3. Cliquez sur **Run AutoSSL**
4. Attendez quelques minutes

OU

1. Allez dans **Let's Encrypt SSL**
2. Sélectionnez votre domaine
3. Cliquez sur **Issue**

### 7.2 Forcer HTTPS

Le fichier `.htaccess` créé précédemment force déjà HTTPS.

### 7.3 Vérifier SSL

```bash
# Tester votre domaine
curl -I https://votredomaine.com
# Doit retourner HTTP/2 200 ou HTTP/1.1 200
```

Ou visitez: https://www.ssllabs.com/ssltest/

---

## 8. Tests et Vérification

### 8.1 Vérifier les Services

```bash
# Script de vérification
nano ~/wewa_platform/check_services.sh
```

Contenu:

```bash
#!/bin/bash

echo "===== Vérification des Services Wewa Platform ====="
echo ""

# Redis
echo "📡 Redis:"
if ~/redis/bin/redis-cli ping > /dev/null 2>&1; then
    echo "  ✓ En cours d'exécution"
else
    echo "  ✗ Arrêté"
fi

# PostgreSQL
echo ""
echo "🗄️  PostgreSQL:"
if pg_isready -h localhost > /dev/null 2>&1; then
    echo "  ✓ En cours d'exécution"
else
    echo "  ✗ Arrêté ou non accessible"
fi

# Celery Worker
echo ""
echo "⚙️  Celery Worker:"
if pgrep -f "celery worker" > /dev/null; then
    echo "  ✓ En cours d'exécution"
    echo "  PID: $(pgrep -f 'celery worker')"
else
    echo "  ✗ Arrêté"
fi

# Celery Beat
echo ""
echo "⏰ Celery Beat:"
if pgrep -f "celery beat" > /dev/null; then
    echo "  ✓ En cours d'exécution"
    echo "  PID: $(pgrep -f 'celery beat')"
else
    echo "  ✗ Arrêté"
fi

# Gunicorn
echo ""
echo "🦄 Gunicorn:"
if pgrep -f "gunicorn" > /dev/null; then
    echo "  ✓ En cours d'exécution"
    echo "  PID: $(pgrep -f 'gunicorn')"
else
    echo "  ✗ Arrêté"
fi

echo ""
echo "================================================"
```

Rendre exécutable et lancer:

```bash
chmod +x ~/wewa_platform/check_services.sh
~/wewa_platform/check_services.sh
```

### 8.2 Tester les Endpoints

```bash
# Tester l'API
curl https://votredomaine.com/api/users/login/ -I

# Tester l'admin
curl https://votredomaine.com/admin/ -I

# Tester les fichiers statiques
curl https://votredomaine.com/static/admin/css/base.css -I
```

### 8.3 Vérifier les Logs

```bash
# Log Gunicorn (erreurs)
tail -f ~/wewa_platform/logs/gunicorn_error.log

# Log Gunicorn (accès)
tail -f ~/wewa_platform/logs/gunicorn_access.log

# Log Celery Worker
tail -f ~/wewa_platform/logs/celery_worker.log

# Log Celery Beat
tail -f ~/wewa_platform/logs/celery_beat.log

# Log Django (si configuré)
tail -f ~/wewa_platform/logs/django.log
```

### 8.4 Tests Fonctionnels

**Test 1: Administration**
1. Allez sur `https://votredomaine.com/admin/`
2. Connectez-vous avec votre superutilisateur
3. Vérifiez que toutes les sections sont accessibles

**Test 2: API Login**
```bash
curl -X POST https://votredomaine.com/api/users/login/ \
    -H "Content-Type: application/json" \
    -d '{"username": "testuser", "password": "testpassword"}'
```

**Test 3: Notifications Async**
```bash
# Créer une notification via l'API
curl -X POST https://votredomaine.com/api/notifications/ \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer YOUR_TOKEN" \
    -d '{"recipient": 1, "message": "Test", "type": "info"}'

# Vérifier le log Celery pour voir la tâche exécutée
tail -n 50 ~/wewa_platform/logs/celery_worker.log
```

---

## 9. Maintenance et Monitoring

### 9.1 Configuration des Cron Jobs

```bash
# Ouvrir crontab
crontab -e

# Ajouter ces lignes:

# Démarrer Redis au redémarrage
@reboot ~/redis/bin/redis-server ~/redis/conf/redis.conf

# Démarrer les services au redémarrage
@reboot sleep 30 && ~/wewa_platform/start_celery_worker.sh
@reboot sleep 30 && ~/wewa_platform/start_celery_beat.sh
@reboot sleep 30 && ~/wewa_platform/start_gunicorn.sh

# Vérifier les services toutes les 5 minutes
*/5 * * * * ~/wewa_platform/check_services.sh > ~/wewa_platform/logs/health_check.log 2>&1

# Nettoyer les vieux logs chaque semaine (dimanche à 3h)
0 3 * * 0 find ~/wewa_platform/logs -name "*.log" -mtime +30 -delete

# Sauvegarder la base de données tous les jours à 2h du matin
0 2 * * * pg_dump -h localhost -U username_wewa_user username_wewa_db > ~/backups/wewa_db_$(date +\%Y\%m\%d).sql
```

### 9.2 Script de Redémarrage

```bash
nano ~/wewa_platform/restart_all.sh
```

Contenu:

```bash
#!/bin/bash

echo "🔄 Redémarrage de tous les services..."

# Arrêter tous les services
pkill -f 'celery worker'
pkill -f 'celery beat'
pkill -f 'gunicorn'

echo "⏳ Attente de 3 secondes..."
sleep 3

# Redémarrer Redis (si nécessaire)
if ! ~/redis/bin/redis-cli ping > /dev/null 2>&1; then
    ~/redis/bin/redis-server ~/redis/conf/redis.conf
    echo "✓ Redis redémarré"
fi

# Redémarrer Celery
~/wewa_platform/start_celery_worker.sh
~/wewa_platform/start_celery_beat.sh

# Redémarrer Gunicorn
~/wewa_platform/start_gunicorn.sh

echo "⏳ Attente de 3 secondes..."
sleep 3

# Vérifier
~/wewa_platform/check_services.sh

echo "✅ Redémarrage terminé!"
```

Rendre exécutable:

```bash
chmod +x ~/wewa_platform/restart_all.sh
```

### 9.3 Monitoring avec Logs

**Créer un script de surveillance:**

```bash
nano ~/wewa_platform/monitor_logs.sh
```

Contenu:

```bash
#!/bin/bash

LOG_DIR="$HOME/wewa_platform/logs"

echo "📊 Surveillance des Logs Wewa Platform"
echo "========================================"
echo ""

# Erreurs Gunicorn (dernières 10)
echo "🔴 Dernières erreurs Gunicorn:"
tail -n 10 $LOG_DIR/gunicorn_error.log | grep -i error || echo "  Aucune erreur récente"
echo ""

# Tâches Celery échouées
echo "⚠️  Tâches Celery échouées:"
tail -n 50 $LOG_DIR/celery_worker.log | grep -i "failed\|error\|exception" | tail -n 5 || echo "  Aucune tâche échouée"
echo ""

# Statistiques d'accès
echo "📈 Statistiques d'accès (dernière heure):"
tail -n 100 $LOG_DIR/gunicorn_access.log | awk '{print $7}' | sort | uniq -c | sort -rn | head -10
echo ""

# Espace disque
echo "💾 Espace disque:"
df -h ~ | grep -v Filesystem
echo ""

# Utilisation mémoire
echo "🧠 Utilisation mémoire:"
free -h | grep -E "Mem|Swap"
echo ""
```

Rendre exécutable:

```bash
chmod +x ~/wewa_platform/monitor_logs.sh
```

### 9.4 Mise à Jour de l'Application

Pour mettre à jour l'application:

```bash
# Utiliser le script de déploiement
~/wewa_platform/deploy.sh
```

OU manuellement:

```bash
cd ~/wewa_platform
source env/bin/activate

# Récupérer les modifications
git pull origin main

# Installer les nouvelles dépendances
pip install -r requirements-prod.txt

# Migrations
cd backend
python manage.py migrate --settings=main.settings_prod

# Collecter les statiques
python manage.py collectstatic --noinput --settings=main.settings_prod

# Redémarrer
~/wewa_platform/restart_all.sh
```

---

## 10. Dépannage

### Problème 1: L'Application ne Démarre Pas

**Symptômes**: Erreur 500 ou page blanche

**Solutions**:

```bash
# 1. Vérifier les logs
tail -n 100 ~/wewa_platform/logs/gunicorn_error.log

# 2. Vérifier le fichier .env
cat ~/wewa_platform/.env

# 3. Tester la configuration Django
cd ~/wewa_platform/backend
source ~/wewa_platform/env/bin/activate
python manage.py check --settings=main.settings_prod

# 4. Vérifier les permissions
ls -la ~/wewa_platform/backend/media
ls -la ~/wewa_platform/logs

# 5. Redémarrer Gunicorn
pkill -f gunicorn
~/wewa_platform/start_gunicorn.sh
```

### Problème 2: Erreurs de Base de Données

**Symptômes**: "could not connect to server" ou "FATAL: password authentication failed"

**Solutions**:

```bash
# 1. Vérifier PostgreSQL
pg_isready -h localhost

# 2. Tester la connexion
psql -h localhost -U username_wewa_user -d username_wewa_db

# 3. Vérifier les credentials dans .env
cat ~/wewa_platform/.env | grep DB_

# 4. Recréer la base si nécessaire (ATTENTION: supprime les données!)
dropdb -h localhost -U username_wewa_user username_wewa_db
createdb -h localhost -U username_wewa_user username_wewa_db
python manage.py migrate --settings=main.settings_prod
```

### Problème 3: Celery ne Traite Pas les Tâches

**Symptômes**: Les notifications ne partent pas, les tâches sont en attente

**Solutions**:

```bash
# 1. Vérifier Redis
~/redis/bin/redis-cli ping

# 2. Voir les tâches en attente
~/redis/bin/redis-cli -n 0 LLEN celery

# 3. Vérifier le log Celery
tail -n 100 ~/wewa_platform/logs/celery_worker.log

# 4. Redémarrer Celery
pkill -f 'celery worker'
pkill -f 'celery beat'
~/wewa_platform/start_celery_worker.sh
~/wewa_platform/start_celery_beat.sh

# 5. Tester manuellement une tâche
cd ~/wewa_platform/backend
source ~/wewa_platform/env/bin/activate
python manage.py shell --settings=main.settings_prod

>>> from notifications.tasks import send_notification_async
>>> result = send_notification_async.delay(user_id=1, message="Test", type="info")
>>> result.ready()  # True si la tâche est terminée
>>> result.result  # Résultat de la tâche
```

### Problème 4: Les Fichiers Statiques ne se Chargent Pas

**Symptômes**: CSS/JS manquants, admin sans style

**Solutions**:

```bash
# 1. Recollecte des fichiers statiques
cd ~/wewa_platform/backend
source ~/wewa_platform/env/bin/activate
python manage.py collectstatic --clear --noinput --settings=main.settings_prod

# 2. Vérifier les permissions
chmod -R 755 ~/wewa_platform/backend/staticfiles

# 3. Vérifier le .htaccess
cat ~/public_html/.htaccess | grep static

# 4. Tester l'accès direct
curl -I https://votredomaine.com/static/admin/css/base.css

# 5. Vérifier STATIC_ROOT dans settings
cd ~/wewa_platform/backend
python manage.py shell --settings=main.settings_prod
>>> from django.conf import settings
>>> print(settings.STATIC_ROOT)
>>> print(settings.STATICFILES_DIRS)
```

### Problème 5: Erreurs de Connexion (Connection Refused)

**Symptômes**: "Connection refused" ou "502 Bad Gateway"

**Solutions**:

```bash
# 1. Vérifier que Gunicorn tourne
ps aux | grep gunicorn

# 2. Vérifier le port
netstat -tuln | grep 8000

# 3. Tester localement
curl http://127.0.0.1:8000/admin/

# 4. Vérifier le .htaccess proxy
cat ~/public_html/.htaccess | grep -A 5 "RewriteRule"

# 5. Redémarrer Apache (via cPanel)
# Dans cPanel > Restart Services > Apache
```

### Commandes Utiles

```bash
# Voir tous les processus Python
ps aux | grep python

# Arrêter tous les processus Celery
pkill -9 -f celery

# Voir l'utilisation des ressources
top -u $(whoami)

# Voir les connexions réseau
netstat -tuln | grep -E '6379|5432|8000'

# Taille des dossiers
du -sh ~/wewa_platform/*

# Dernières lignes de tous les logs
tail -f ~/wewa_platform/logs/*.log

# Vérifier les erreurs système
dmesg | tail -n 50

# Voir les variables d'environnement
source ~/wewa_platform/env/bin/activate
cd ~/wewa_platform/backend
python manage.py shell --settings=main.settings_prod
>>> import os
>>> print(os.environ.get('DEBUG'))
>>> from django.conf import settings
>>> print(settings.DEBUG)
```

---

## 📋 Checklist de Déploiement

### Avant le Déploiement

- [ ] Compte cPanel avec accès SSH
- [ ] Python 3.10+ disponible
- [ ] PostgreSQL accessible
- [ ] Redis installé ou installable
- [ ] Domaine/sous-domaine configuré
- [ ] Certificat SSL prêt (Let's Encrypt)
- [ ] Code poussé sur Git
- [ ] `.env.production` créé avec toutes les variables
- [ ] `requirements-prod.txt` à jour
- [ ] Scripts de déploiement créés
- [ ] `passenger_wsgi.py` créé
- [ ] `.htaccess` préparé

### Pendant le Déploiement

- [ ] Connexion SSH établie
- [ ] Base de données PostgreSQL créée
- [ ] Utilisateur DB créé avec privilèges
- [ ] Redis installé et démarré
- [ ] Projet cloné ou uploadé
- [ ] Environnement virtuel créé
- [ ] Dépendances installées
- [ ] `.env` configuré correctement
- [ ] Migrations exécutées
- [ ] Superutilisateur créé
- [ ] Fichiers statiques collectés
- [ ] Celery Worker démarré
- [ ] Celery Beat démarré
- [ ] Gunicorn démarré
- [ ] `.htaccess` configuré dans public_html
- [ ] SSL activé et vérifié

### Après le Déploiement

- [ ] Tous les services en cours d'exécution
- [ ] `/admin/` accessible et fonctionnel
- [ ] API endpoints répondent correctement
- [ ] Notifications async fonctionnent
- [ ] Fichiers statiques se chargent
- [ ] Logs sans erreurs critiques
- [ ] Cron jobs configurés
- [ ] Scripts de monitoring actifs
- [ ] Documentation mise à jour
- [ ] Backup automatique configuré

---

## 📚 Ressources Supplémentaires

### Documentation Officielle

- [Django Deployment Checklist](https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/)
- [Celery Documentation](https://docs.celeryq.dev/en/stable/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Redis Documentation](https://redis.io/docs/)

### Commandes Rapides

```bash
# Statut rapide
~/wewa_platform/check_services.sh

# Redémarrer tout
~/wewa_platform/restart_all.sh

# Voir les logs en temps réel
tail -f ~/wewa_platform/logs/*.log

# Déployer une mise à jour
~/wewa_platform/deploy.sh

# Monitoring
~/wewa_platform/monitor_logs.sh
```

### Contacts Support

- **Support Hébergeur**: Consultez la documentation de votre hébergeur cPanel
- **Django**: https://www.djangoproject.com/
- **Celery**: https://docs.celeryq.dev/

---

## ✅ Conclusion

Votre application **Wewa Platform** est maintenant déployée sur cPanel avec:

✓ **Django 5.0** en production avec Gunicorn
✓ **PostgreSQL** pour la base de données
✓ **Redis** + **Celery** pour les tâches asynchrones
✓ **SSL/HTTPS** avec Let's Encrypt
✓ **Monitoring** avec logs et cron jobs
✓ **Scripts automatisés** pour déploiement et maintenance

**Prochaines étapes recommandées:**

1. Configurer un système de backup automatique
2. Mettre en place un monitoring avec Sentry
3. Optimiser les performances avec un CDN
4. Configurer les notifications SMS (Twilio)
5. Configurer les push notifications (Firebase)

**Bon déploiement! 🚀**
