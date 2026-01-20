"""
Moteur de tarification dynamique.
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
        demand_level: str = 'normal'
    ) -> Dict:
        """
        Calcule le prix de la course.
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Durée en minutes (estimée si non fournie)
            traffic_condition: 'light', 'normal', 'moderate', 'heavy', 'peak'
            demand_level: 'low', 'normal', 'medium', 'high', 'surge'
        
        Returns:
            Dictionnaire avec détails du pricing
        """
        if duration_min is None:
            duration_min = (distance_km / float(self.config.average_speed_kmh)) * 60
        
        # Calcul du coût de base
        base_cost = float(self.calculate_base_cost(distance_km, duration_min))
        
        # Calcul du prix de base
        base_price = (
            float(self.config.base_fare) +
            (distance_km * float(self.config.price_per_km)) +
            (duration_min * float(self.config.price_per_min))
        )
        
        # Multiplicateurs
        traffic_mult = float(self.config.get_traffic_multiplier(traffic_condition))
        demand_mult = float(self.config.get_demand_multiplier(demand_level))
        
        # Appliquer les multiplicateurs
        our_price = base_price * traffic_mult * demand_mult
        
        # Vérifier si surge pricing appliqué
        surge_applied = (traffic_mult > 1.0 or demand_mult > 1.0)
        
        # Plafond de surge
        max_surge_price = base_price * float(self.config.surge_cap_multiplier)
        if our_price > max_surge_price:
            our_price = max_surge_price
        
        # Garantir marge minimum de 5%
        min_acceptable_price = base_cost * 1.05
        if our_price < min_acceptable_price:
            our_price = min_acceptable_price
        
        # Arrondir aux 10 CDF les plus proches
        our_price = round(our_price / 10) * 10
        
        # Marge réelle
        actual_margin_cdf = our_price - base_cost
        actual_margin_pct = (actual_margin_cdf / our_price) * 100 if our_price > 0 else 0
        
        return {
            'distance_km': round(distance_km, 2),
            'duration_min': round(duration_min, 1),
            'our_price': round(our_price, 0),
            'surge_applied': surge_applied,
            'traffic_condition': traffic_condition,
            'demand_level': demand_level,
            # Internal data for logging/analytics
            '_base_cost': round(base_cost, 0),
            '_actual_margin_cdf': round(actual_margin_cdf, 0),
            '_actual_margin_pct': round(actual_margin_pct, 2)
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
