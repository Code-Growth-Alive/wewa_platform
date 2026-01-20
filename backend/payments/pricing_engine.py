"""
Moteur de tarification dynamique basé sur le modèle Yango.
Tous les paramètres sont configurables via PricingConfig.
"""
from decimal import Decimal
from typing import Dict
from datetime import time as datetime_time
from django.utils import timezone


class DynamicPricingEngine:
    """
    Moteur de calcul de prix dynamique configurable.
    Utilise les paramètres de PricingConfig au lieu de constantes statiques.
    """
    
    def __init__(self, config):
        """
        Initialiser le moteur avec une configuration.
        
        Args:
            config: Instance de PricingConfig
        """
        self.config = config
    
    def calculate_yango_price(self, distance_km: float, duration_min: float = None) -> Decimal:
        """
        Calcule le prix Yango pour comparaison.
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Durée en minutes (estimée si non fournie)
        
        Returns:
            Prix Yango en CDF
        """
        if duration_min is None:
            duration_min = (distance_km / float(self.config.average_speed_kmh)) * 60
        
        yango_price = (
            float(self.config.yango_base_fare) +
            (distance_km * float(self.config.yango_price_per_km)) +
            (duration_min * float(self.config.yango_price_per_min))
        )
        return Decimal(str(round(yango_price, 0)))
    
    def calculate_base_cost(self, distance_km: float, duration_min: float = None) -> Decimal:
        """
        Calcule le coût d'exploitation de base.
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Durée en minutes
        
        Returns:
            Coût de base en CDF
        """
        if duration_min is None:
            duration_min = (distance_km / float(self.config.average_speed_kmh)) * 60
        
        fuel_cost = distance_km * float(self.config.fuel_cost_per_km)
        time_cost = duration_min * float(self.config.time_cost_per_min)
        
        return Decimal(str(round(fuel_cost + time_cost, 0)))
    
    def calculate_our_price(
        self,
        distance_km: float,
        duration_min: float = None,
        traffic_condition: str = 'normal',
        demand_level: str = 'normal',
        ensure_beat_yango: bool = True,
        target_discount_pct: float = 3.0
    ) -> Dict:
        """
        Calcule notre prix compétitif basé sur le modèle Yango.
        
        BUSINESS MODEL:
        - Conditions normales: Battre Yango sur le PRIX (1-6% moins cher)
        - Heures de pointe: Battre Yango sur la VITESSE (jusqu'à +15% autorisé)
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Durée en minutes (estimée si non fournie)
            traffic_condition: 'light', 'normal', 'moderate', 'heavy', 'peak'
            demand_level: 'low', 'normal', 'medium', 'high', 'surge'
            ensure_beat_yango: Si True, toujours battre Yango en conditions normales
            target_discount_pct: Objectif de réduction vs Yango (défaut: 3%)
        
        Returns:
            Dictionnaire avec détails du pricing
        """
        if duration_min is None:
            duration_min = (distance_km / float(self.config.average_speed_kmh)) * 60
        
        # Calcul du prix Yango
        yango_price = float(self.calculate_yango_price(distance_km, duration_min))
        
        # Calcul du coût de base
        base_cost = float(self.calculate_base_cost(distance_km, duration_min))
        
        # Marge de profit cible pour cette distance
        target_margin = float(self.config.get_margin_for_distance(distance_km))
        
        # Prix de base avec réduction cible
        base_discount = target_discount_pct / 100
        our_base_price = yango_price * (1 - base_discount)
        
        # Multiplicateurs
        traffic_mult = float(self.config.get_traffic_multiplier(traffic_condition))
        demand_mult = float(self.config.get_demand_multiplier(demand_level))
        
        # Multiplicateur combiné (pondéré à 50%)
        combined_mult = ((traffic_mult - 1.0) * 0.5 + 1.0) * ((demand_mult - 1.0) * 0.5 + 1.0)
        our_price = our_base_price * combined_mult
        
        # Prix avant plafonnement
        uncapped_price = our_price
        
        # Plafond de surge: Ne jamais dépasser Yango de plus de 15%
        surge_cap = yango_price * float(self.config.surge_cap_multiplier)
        cap_applied = False
        surge_applied = False
        
        # Vérifier si conditions normales
        is_normal_conditions = (
            traffic_condition in ['light', 'normal'] and 
            demand_level in ['low', 'normal']
        )
        
        # Appliquer le plafond de surge
        if our_price > surge_cap:
            our_price = surge_cap
            cap_applied = True
            surge_applied = True
        
        # Logique de compétitivité
        if is_normal_conditions:
            # Conditions normales: TOUJOURS battre Yango (au moins 1% moins cher)
            if ensure_beat_yango and our_price >= yango_price:
                our_price = yango_price * 0.99
                cap_applied = True
                surge_applied = False
        else:
            # Conditions extrêmes: Autoriser prix plus élevé (jusqu'à +15%)
            if our_price > yango_price:
                surge_applied = True
        
        # Garantir marge minimum de 5%
        min_acceptable_price = base_cost * 1.05
        if our_price < min_acceptable_price:
            our_price = min_acceptable_price
        
        # Arrondir aux 10 CDF les plus proches
        our_price = round(our_price / 10) * 10
        uncapped_price = round(uncapped_price / 10) * 10
        
        # Calculs des économies
        savings_cdf = yango_price - our_price
        savings_pct = (savings_cdf / yango_price) * 100 if yango_price > 0 else 0
        
        # Marge réelle
        actual_margin_cdf = our_price - base_cost
        actual_margin_pct = (actual_margin_cdf / our_price) * 100 if our_price > 0 else 0
        
        # Explication du business model
        if is_normal_conditions:
            business_model = "Battement sur le PRIX: Moins cher que Yango"
            value_prop = "price"
        else:
            if surge_applied:
                business_model = "Battement sur la VITESSE: Plus rapide que les voitures, surge pricing actif"
                value_prop = "speed_surge"
            else:
                business_model = "Battement sur la VITESSE: Plus rapide que les voitures, prix compétitif"
                value_prop = "speed_price"
        
        return {
            'distance_km': round(distance_km, 2),
            'duration_min': round(duration_min, 1),
            'base_cost': round(base_cost, 0),
            'target_margin_pct': round(target_margin * 100, 1),
            'traffic_condition': traffic_condition,
            'traffic_multiplier': round(traffic_mult, 3),
            'demand_level': demand_level,
            'demand_multiplier': round(demand_mult, 3),
            'combined_multiplier': round(combined_mult, 3),
            'is_normal_conditions': is_normal_conditions,
            'uncapped_price': round(uncapped_price, 0),
            'surge_cap': round(surge_cap, 0),
            'cap_applied': cap_applied,
            'surge_applied': surge_applied,
            'our_price': round(our_price, 0),
            'yango_price': round(yango_price, 0),
            'savings_cdf': round(savings_cdf, 0),
            'savings_pct': round(savings_pct, 2),
            'actual_margin_cdf': round(actual_margin_cdf, 0),
            'actual_margin_pct': round(actual_margin_pct, 2),
            'beats_yango': our_price < yango_price,
            'business_model_explanation': business_model,
            'value_proposition': value_prop
        }
    
    def get_traffic_for_time(self, hour: int, is_weekend: bool = False) -> str:
        """
        Détermine les conditions de trafic en fonction de l'heure.
        
        Args:
            hour: Heure de la journée (0-23)
            is_weekend: Si c'est le weekend
        
        Returns:
            Condition de trafic
        """
        # Trafic plus fluide les weekends
        if is_weekend:
            if 6 <= hour < 12:
                return 'light'
            elif 12 <= hour < 18:
                return 'normal'
            else:
                return 'light'
        
        # Patterns de trafic en semaine
        time_traffic_map = {
            'early_morning': (5, 7, 'light'),
            'morning_rush': (7, 9.5, 'heavy'),
            'mid_morning': (9.5, 12, 'moderate'),
            'lunch': (12, 14, 'heavy'),
            'afternoon': (14, 17, 'normal'),
            'evening_rush': (17, 20, 'peak'),
            'evening': (20, 23, 'moderate'),
            'night': (23, 5, 'light')
        }
        
        for period_name, (start, end, traffic) in time_traffic_map.items():
            if start < end:
                if start <= hour < end:
                    return traffic
            else:  # Gérer le passage à minuit
                if hour >= start or hour < end:
                    return traffic
        
        return 'normal'
    
    def get_current_traffic_condition(self) -> str:
        """
        Obtient les conditions de trafic actuelles basées sur l'heure.
        
        Returns:
            Condition de trafic actuelle
        """
        now = timezone.now()
        hour = now.hour
        is_weekend = now.weekday() >= 5  # Samedi = 5, Dimanche = 6
        
        return self.get_traffic_for_time(hour, is_weekend)
