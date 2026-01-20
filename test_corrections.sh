#!/bin/bash

# Script de test rapide pour les corrections

echo "🧪 Tests des Corrections Wewa Platform"
echo "======================================"
echo ""

# Variables
BASE_URL="http://localhost:8000"
ADMIN_EMAIL="admin@example.com"
ADMIN_PASSWORD="admin123"

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "📋 Ce que vous devez tester manuellement:"
echo ""

echo -e "${YELLOW}Test 1: Assignation de Chauffeur (Route Fleet)${NC}"
echo "  1. Connectez-vous en tant qu'OWNER"
echo "  2. Créez une moto si nécessaire"
echo "  3. Obtenez l'ID d'un chauffeur disponible"
echo "  4. Testez l'assignation:"
echo ""
echo "  curl -X POST $BASE_URL/api/motorcycles/fleet/{motorcycle_id}/assign_driver/ \\"
echo "       -H 'Authorization: Bearer YOUR_OWNER_TOKEN' \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"driver_id\": DRIVER_ID}'"
echo ""
echo "  ✅ Résultat attendu: {\"message\": \"Chauffeur assigné avec succès\", ...}"
echo "  ❌ Avant: {\"error\": \"driver_id requis\"} même avec driver_id fourni"
echo ""

echo -e "${YELLOW}Test 2: Assignation de Chauffeur (Route Motorcycles)${NC}"
echo "  1. Connectez-vous en tant qu'ADMIN ou OWNER"
echo "  2. Testez l'assignation:"
echo ""
echo "  curl -X POST $BASE_URL/api/motorcycles/{motorcycle_id}/assign_driver/ \\"
echo "       -H 'Authorization: Bearer YOUR_TOKEN' \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"driver_id\": DRIVER_ID}'"
echo ""
echo "  ✅ Résultat attendu: {\"message\": \"Chauffeur assigné avec succès\", ...}"
echo "  ❌ Avant: {\"driver_id\": [\"Chauffeur introuvable\"]} même avec ID valide"
echo ""

echo -e "${YELLOW}Test 3: Demande de Course par Admin${NC}"
echo "  1. Connectez-vous en tant qu'ADMIN"
echo "  2. Testez la demande de course:"
echo ""
echo "  curl -X POST $BASE_URL/api/rides/rides/ \\"
echo "       -H 'Authorization: Bearer YOUR_ADMIN_TOKEN' \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{"
echo "         \"pickup_location\": 1,"
echo "         \"destination\": 2,"
echo "         \"ride_type\": \"STANDARD\""
echo "       }'"
echo ""
echo "  ✅ Résultat attendu: Course créée avec succès"
echo "  ❌ Avant: {\"error\": \"Seuls les clients peuvent demander une course\"}"
echo ""

echo -e "${YELLOW}Test 4: Demande de Course par Owner${NC}"
echo "  1. Connectez-vous en tant qu'OWNER"
echo "  2. Même requête que Test 3"
echo ""
echo "  ✅ Résultat attendu: Course créée avec succès"
echo "  ❌ Avant: {\"error\": \"Seuls les clients peuvent demander une course\"}"
echo ""

echo -e "${YELLOW}Test 5: Vérification du Profil Client Auto-créé${NC}"
echo "  Après qu'un admin/owner ait demandé une course:"
echo ""
echo "  1. Allez sur: http://localhost:8000/admin/users/customer/"
echo "  2. Cherchez un Customer avec national_id=\"AUTO-{user_id}\""
echo "  3. Vérifiez que l'utilisateur lié est bien l'admin/owner"
echo ""
echo "  ✅ Résultat attendu: Profil Customer auto-créé visible"
echo ""

echo "======================================"
echo ""
echo "📝 Notes:"
echo "  - Le serveur tourne sur: http://localhost:8000"
echo "  - Admin panel: http://localhost:8000/admin/"
echo "  - API root: http://localhost:8000/api/"
echo ""
echo "  Pour obtenir un token d'admin:"
echo "  curl -X POST $BASE_URL/api/users/login/ \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"email\": \"$ADMIN_EMAIL\", \"password\": \"$ADMIN_PASSWORD\"}'"
echo ""
echo "🔍 Vérifier les logs du serveur dans l'autre terminal"
echo ""
