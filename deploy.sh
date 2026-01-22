#!/bin/bash

echo "🚀 Démarrage du déploiement Wewa Platform..."

# Variables
PROJECT_DIR="$HOME/wewa_platform"
VENV_DIR="$HOME/env"  # Shared cPanel Python environment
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
pip install -r requirements-prod.txt --user
log_info "Dépendances installées"

# 6. Collecter les fichiers statiques
cd $BACKEND_DIR
log_info "Collecte des fichiers statiques..."
python manage.py collectstatic --noinput
log_info "Fichiers statiques collectés"

# 7. Effectuer les migrations
log_info "Application des migrations..."
python manage.py migrate --settings=main.settings_prod
log_info "Migrations app

# 8. Redémarrer l'application
log_info "Redémarrage de l'application..."

# Touch passenger_wsgi.py to restart the app via Passenger
touch $PROJECT_DIR/passenger_wsgi.py
log_info "Application redémarrée via Passenger"

# Note: Redis is managed separately via cPanel App
log_info "Redis app running via cPanel (no restart needed)"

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

# 10. 2
log_info "Application configurée et prête"Configuration:"
echo "  - Database: SQLite (db.sqlite3)"
echo "  - Environment: Shared cPanel Python env"
echo "  - Redis: Running via cPanel App"
echo "  - Server: Passenger WSGI"
echo ""
echo "🌐 Testez votre site:"
echo "  - https://wewa.havenportail.com/admin/"
echo "  - https://wewa.havenportail.com/api/users/login/"
echo ""
echo "📝 Note: Migrez vers PostgreSQL lors du passage au serveur client