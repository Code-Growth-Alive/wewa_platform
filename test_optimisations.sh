#!/bin/bash
# Script de test des nouvelles optimisations backend WEWA

BASE_URL="http://localhost:8000"
echo "🧪 Test des Optimisations Backend WEWA"
echo "======================================="
echo ""

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Vérifier que le serveur est accessible
echo "1️⃣  Test: Serveur accessible"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $BASE_URL/api/docs/)
if [ $HTTP_CODE -eq 200 ]; then
    echo -e "${GREEN}✅ Serveur accessible (HTTP $HTTP_CODE)${NC}"
else
    echo -e "${RED}❌ Serveur inaccessible (HTTP $HTTP_CODE)${NC}"
    exit 1
fi
echo ""

# Test 2: Estimation de prix (sans authentification pour voir l'erreur attendue)
echo "2️⃣  Test: Endpoint d'estimation de prix"
echo "   POST $BASE_URL/api/payments/estimate/"
RESPONSE=$(curl -s -X POST "$BASE_URL/api/payments/estimate/" \
  -H "Content-Type: application/json" \
  -d '{
    "distance_km": 10.5,
    "duration_min": 25,
    "service_type": "standard"
  }')

echo "   Response: $RESPONSE"
if echo "$RESPONSE" | grep -q "detail"; then
    echo -e "${YELLOW}⚠️  Authentification requise (attendu)${NC}"
else
    echo -e "${GREEN}✅ Endpoint répond${NC}"
fi
echo ""

# Test 3: Courses disponibles (sans authentification)
echo "3️⃣  Test: Endpoint courses disponibles"
echo "   GET $BASE_URL/api/rides/available/"
RESPONSE=$(curl -s -X GET "$BASE_URL/api/rides/available/")
echo "   Response: $RESPONSE"
if echo "$RESPONSE" | grep -q "detail"; then
    echo -e "${YELLOW}⚠️  Authentification requise (attendu)${NC}"
else
    echo -e "${GREEN}✅ Endpoint répond${NC}"
fi
echo ""

# Test 4: Vérifier que les nouveaux champs sont dans le schéma
echo "4️⃣  Test: Vérification du schéma API"
echo "   Recherche de 'duration_min' et 'service_type' dans le schéma..."
SCHEMA_RESPONSE=$(curl -s "$BASE_URL/api/schema/")

if echo "$SCHEMA_RESPONSE" | grep -q "duration_min"; then
    echo -e "${GREEN}✅ Champ 'duration_min' trouvé dans le schéma${NC}"
else
    echo -e "${RED}❌ Champ 'duration_min' non trouvé${NC}"
fi

if echo "$SCHEMA_RESPONSE" | grep -q "service_type"; then
    echo -e "${GREEN}✅ Champ 'service_type' trouvé dans le schéma${NC}"
else
    echo -e "${RED}❌ Champ 'service_type' non trouvé${NC}"
fi
echo ""

# Test 5: Check des migrations
echo "5️⃣  Test: Vérification des migrations"
cd /home/destin-biringanine/Projets/wewa_platform/backend
if ls rides/migrations/*add_duration_and_service_type.py 2>/dev/null; then
    echo -e "${GREEN}✅ Migration créée${NC}"
else
    echo -e "${RED}❌ Migration non trouvée${NC}"
fi
echo ""

echo "======================================="
echo "✨ Tests terminés!"
echo ""
echo "📝 Pour tester avec authentification:"
echo "   1. Créer un utilisateur: python manage.py createsuperuser"
echo "   2. Obtenir un token: curl -X POST $BASE_URL/api/mobile/token/ -d 'phone=XXX&password=XXX'"
echo "   3. Utiliser le token: curl -H 'Authorization: Bearer <token>' ..."
echo ""
echo "📚 Documentation complète:"
echo "   - Swagger: $BASE_URL/api/docs/"
echo "   - ReDoc: $BASE_URL/api/redoc/"
echo "   - Guide: /GUIDE_MIGRATION.md"
echo "   - Workflow: /API_WORKFLOW_DOCUMENTATION.md"
