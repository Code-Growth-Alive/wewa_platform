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
echo "  - https://wewa.havenportail.com/admin/"
echo "  - https://wewa.havenportail.com/api/users/login/"
echo ""