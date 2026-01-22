# 🚀 Déploiement cPanel - TEST

Guide rapide pour déployer Wewa Platform sur cPanel pour les tests.

## 📋 Prérequis sur cPanel

- [ ] Python App créée (Python 3.x)
- [ ] Redis App installé et en cours d'exécution
- [ ] Environnement virtuel partagé à `~/env`
- [ ] Accès SSH activé (optionnel mais recommandé)

## 📦 Étape 1: Préparer les fichiers localement

```bash
# Nettoyer les fichiers inutiles
cd /home/destin-biringanine/Projets/wewa_platform
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete
rm -rf env/  # Ne pas uploader l'environnement local
```

## 📤 Étape 2: Uploader sur cPanel

### Option A: Via File Manager cPanel
1. Compresser le projet: `tar -czf wewa_platform.tar.gz backend/ passenger_wsgi.py requirements-prod.txt deploy.sh README.md`
2. Uploader `wewa_platform.tar.gz` via File Manager
3. Extraire dans `~/wewa_platform/`

### Option B: Via SSH/SFTP
```bash
# Sur votre machine locale
rsync -avz --exclude='env/' --exclude='__pycache__/' \
  --exclude='*.pyc' --exclude='db.sqlite3' \
  /home/destin-biringanine/Projets/wewa_platform/ \
  username@yourserver.com:~/wewa_platform/
```

## ⚙️ Étape 3: Configuration sur cPanel

### Via SSH:
```bash
# Se connecter en SSH
ssh username@yourserver.com

# Aller dans le répertoire
cd ~/wewa_platform

# Activer l'environnement partagé
source ~/env/bin/activate

# Installer les dépendances
pip install -r requirements-prod.txt --user

# Aller dans backend
cd backend

# Créer la base de données SQLite et appliquer les migrations
python manage.py migrate

# Créer le superutilisateur
python manage.py createsuperuser

# Collecter les fichiers statiques
python manage.py collectstatic --noinput

# Créer les données de test (optionnel)
python create_test_data.py

# Redémarrer l'application
cd ..
touch passenger_wsgi.py
```

## 🔧 Étape 4: Configurer Python App dans cPanel

1. **Setup Python App** dans cPanel
   - Application Root: `/home/username/wewa_platform`
   - Application URL: `yourdomain.com` ou `/wewa`
   - Application Startup File: `passenger_wsgi.py`
   - Application Entry Point: `application`
   - Python Version: 3.x (la même que votre environnement partagé)

2. **Variables d'environnement** (optionnel):
   - `DJANGO_SETTINGS_MODULE` = `main.settings`
   - `PYTHONPATH` = `/home/username/wewa_platform/backend`

3. **Sauvegarder et Redémarrer** l'application

## 🔥 Étape 5: Démarrer Celery (Background Tasks)

### Via Terminal cPanel ou SSH:
```bash
# Terminal 1: Celery Worker
cd ~/wewa_platform/backend
source ~/env/bin/activate
celery -A main worker -l info &

# Terminal 2: Celery Beat (Tâches planifiées)
celery -A main beat -l info &
```

**Note**: Pour production, utilisez supervisor ou un service systemd pour gérer Celery.

## ✅ Étape 6: Vérification

1. **Tester l'API**:
   ```bash
   curl https://yourdomain.com/api/
   ```

2. **Vérifier l'admin**:
   - Aller à `https://yourdomain.com/admin/`
   - Se connecter avec le superutilisateur

3. **Tester les notifications**:
   - Créer un ride via l'API
   - Vérifier que les notifications sont créées

4. **Vérifier Redis**:
   ```bash
   redis-cli ping
   # Devrait retourner: PONG
   ```

5. **Vérifier Celery**:
   ```bash
   celery -A main inspect active
   ```

## 🔄 Mise à jour rapide (après modifications)

```bash
cd ~/wewa_platform

# Récupérer les modifications (si Git)
git pull origin main

# OU uploader les nouveaux fichiers via cPanel

# Installer les nouvelles dépendances
source ~/env/bin/activate
pip install -r requirements-prod.txt --user

# Migrations
cd backend
python manage.py migrate
python manage.py collectstatic --noinput

# Redémarrer
cd ..
touch passenger_wsgi.py

# Redémarrer Celery
pkill -f "celery worker"
pkill -f "celery beat"
cd backend
celery -A main worker -l info &
celery -A main beat -l info &
```

## 📱 Accès à l'application

- **API**: `https://yourdomain.com/api/`
- **Admin**: `https://yourdomain.com/admin/`
- **Documentation**: `https://yourdomain.com/api/schema/docs/`

## 🔍 Debugging

### Logs:
```bash
# Logs Passenger (erreurs Python)
tail -f ~/wewa_platform/tmp/passenger.log

# Logs Django
tail -f ~/wewa_platform/backend/logs/django_errors.log

# Logs Celery
tail -f ~/wewa_platform/backend/logs/celery.log
```

### Problèmes courants:

1. **Module not found**:
   - Vérifier que toutes les dépendances sont installées: `pip list`
   - Réinstaller: `pip install -r requirements-prod.txt --user`

2. **Permission denied**:
   ```bash
   chmod +x deploy.sh
   chmod 755 ~/wewa_platform
   ```

3. **Static files not found**:
   ```bash
   cd backend
   python manage.py collectstatic --noinput
   ```

4. **Database error**:
   ```bash
   cd backend
   python manage.py migrate
   ```

5. **Celery not working**:
   - Vérifier Redis: `redis-cli ping`
   - Redémarrer Celery: `pkill -f celery && celery -A main worker -l info &`

## 📝 Notes importantes

- ✅ Configuration actuelle: SQLite (pour tests)
- ✅ Environnement partagé: `~/env`
- ✅ Redis via cPanel App
- ✅ Pas de .env nécessaire (utilise les défauts)
- ✅ CORS autorisé pour tous (développement)

Pour la production finale, vous devrez:
- Migrer vers PostgreSQL
- Créer un fichier .env avec les secrets
- Configurer ALLOWED_HOSTS
- Désactiver DEBUG
- Configurer HTTPS et les cookies sécurisés
