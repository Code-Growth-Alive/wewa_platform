# 🚀 Guide Rapide - Déploiement cPanel

## En 10 Étapes

### 1️⃣ Préparer le Serveur (cPanel)
```bash
# Accéder à cPanel → Terminal
ssh username@votre-domaine.com -p 21098
```

### 2️⃣ Créer la Base de Données
- cPanel → PostgreSQL Databases
- Créer DB: `wewa_db`
- Créer User: `wewa_user`
- Donner tous les privilèges

### 3️⃣ Uploader le Code
```bash
cd ~
git clone https://github.com/votre-repo/wewa_platform.git
# OU uploader via FTP et décompresser
```

### 4️⃣ Créer l'Environnement Virtuel
```bash
cd ~/wewa_platform
python3.10 -m venv env
source env/bin/activate
pip install -r requirements-prod.txt
```

### 5️⃣ Configurer .env
```bash
cp .env.example .env
nano .env
# Remplir: SECRET_KEY, DB_NAME, DB_USER, DB_PASSWORD, ALLOWED_HOSTS
```

### 6️⃣ Appliquer les Migrations
```bash
cd backend
python manage.py migrate --settings=main.settings_prod
python manage.py createsuperuser --settings=main.settings_prod
```

### 7️⃣ Collecter les Fichiers Statiques
```bash
python manage.py collectstatic --noinput --settings=main.settings_prod
```

### 8️⃣ Démarrer Gunicorn
```bash
nohup gunicorn main.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 4 \
    --daemon \
    --log-file ../logs/gunicorn.log &
```

### 9️⃣ Démarrer Celery
```bash
nohup celery -A main worker --loglevel=info \
    --logfile=../logs/celery_worker.log &

nohup celery -A main beat --loglevel=info \
    --logfile=../logs/celery_beat.log &
```

### 🔟 Configurer le Domaine
- cPanel → Domains
- Créer `.htaccess` avec proxy vers port 8000
- Activer SSL (Let's Encrypt)

## ✅ Vérification

```bash
# Vérifier les services
ps aux | grep -E "gunicorn|celery"

# Tester l'API
curl https://votre-domaine.com/api/

# Accéder à l'admin
https://votre-domaine.com/admin
```

## 🔄 Mise à Jour

```bash
cd ~/wewa_platform
git pull
source env/bin/activate
pip install -r requirements-prod.txt
cd backend
python manage.py migrate --settings=main.settings_prod
python manage.py collectstatic --noinput --settings=main.settings_prod
pkill -f gunicorn && pkill -f celery
# Redémarrer les services (étapes 8 et 9)
```

## 📞 Problèmes Courants

**Site inaccessible?**
```bash
tail -f ~/wewa_platform/logs/gunicorn_error.log
```

**Erreur 500?**
```bash
tail -f ~/wewa_platform/logs/django_errors.log
```

**Celery ne fonctionne pas?**
```bash
redis-cli ping
ps aux | grep celery
```

---

**Voir le guide complet**: [DEPLOIEMENT_CPANEL.md](DEPLOIEMENT_CPANEL.md)
