"""
Modèle de tarification concurrentielle Yango
================================
Stratégie de tarification orientée client compétitif à Yango.

Ce modèle calcule des prix compétitifs en utilisant :
- Des marges bénéficiaires échelonnées en fonction de la distance
- Les coûts d'exploitation (carburant + temps)
- Des multiplicateurs de trafic et de demande
- Une comparaison en temps réel avec les prix Yango

Auteur : El Bachir DIOP
Pour : Jean Claude (JC) - Équipe de tarification concurrentielle
Date : janvier 2026
"""
# Import des librairies: le fichier "requirements" permet de tout installer en un seul Go
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, time
import json
from typing import Dict, Tuple, List
import warnings
warnings.filterwarnings('ignore')

# Initialisation du style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10


class YangoCompetitivePricing:
    """
   Pricing compétitif qui assure de battre Yango.
    BACHIR AU DEVELOPPEUR : 
    - Ces données peuvent varier au fil du temps
    - Permettre à lAdmin de pouvoir changer ces variables afin de rendre l'application autonome
    """
    
    # Constants - PRIX ACTUELS YANGO EN FRANC CONGOLAIS
    YANGO_BASE_FARE = 3100  # CDF
    YANGO_PRICE_PER_KM = 705  # CDF
    YANGO_PRICE_PER_MIN = 150  # CDF
    
    # Surge cap - Ne jamais dépasser les prix de YANGO de plus de 15%
    SURGE_CAP_MULTIPLIER = 1.15  # 15% : dépassement maximum 
    
    # Operating costs - COUTS D'OPERATION PAR KM
    FUEL_COST_PER_KM = 70  # CDF
    TIME_COST_PER_MIN = 21  # CDF
    
    # Average speed - VITESSE MOYENNE POUR LE CALCUL DE LA DUREE
    AVERAGE_SPEED_KMH = 25  # km/h contexte trafic à Kinshasa
    
    # Tiered profit margins - Marges de profit en fonction de la distance (permet de na pas trop charger sur les courtes distances)
    MARGIN_TIERS = {
        (1, 3): 0.10,    # 10% marge pour 1-3 km
        (4, 6): 0.15,    # 15% marge pour 4-6 km
        (7, 10): 0.20,   # 20% marge pour 7-10 km
        (11, 15): 0.25,  # 25% marge pour 11-15 km
        (16, 100): 0.28  # 28% marge pour 16+ km
    }
    
    # Traffic multipliers - multiplicateurs en fonction du trafic
    TRAFFIC_MULTIPLIERS = {
        'light': 1.0,      # Off-peak, traffic fluide
        'normal': 1.15,    # traffic normal
        'moderate': 1.25,  # Avant heures de pointe
        'heavy': 1.35,     # heures de pointe
        'peak': 1.4        # Heures de pointe extremes
    }
    
    # Demand multipliers - multiplicateurs en fonction de la demande
    DEMAND_MULTIPLIERS = {
        'low': 0.9,        # demande faible
        'normal': 1.0,     # demande normale
        'medium': 1.15,    # Demande légèrement élevée
        'high': 1.3,       # Demande élevée
        'surge': 1.5       # Prix heures demande maximale
    }
    
    # Time-based traffic patterns - defintion des schémas (patterns) du trafic en fionction de l'heure de la journée
    TIME_TRAFFIC_MAP = {
        'early_morning': (time(5, 0), time(7, 0), 'light'),
        'morning_rush': (time(7, 0), time(9, 30), 'heavy'),
        'mid_morning': (time(9, 30), time(12, 0), 'moderate'),
        'lunch': (time(12, 0), time(14, 0), 'heavy'),
        'afternoon': (time(14, 0), time(17, 0), 'normal'),
        'evening_rush': (time(17, 0), time(20, 0), 'peak'),
        'evening': (time(20, 0), time(23, 0), 'moderate'),
        'night': (time(23, 0), time(5, 0), 'light')
    }
    
    def __init__(self):
        """Intialisation de la calculatrice de prix."""
        self.pricing_history = []
    
    def calculate_yango_price(self, distance_km: float, duration_min: float = None) -> float:
        """
        Calcule le pricing de Yango pour un déplacement. Sera utile pour la comparaison.
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Temps de parcours en minutes (estimatée si ce n'est donné)
        
        Returns:
            Prix Yango en francs congolais (CDF)
        """
        if duration_min is None:
            duration_min = (distance_km / self.AVERAGE_SPEED_KMH) * 60
        
        yango_price = (
            self.YANGO_BASE_FARE +
            (distance_km * self.YANGO_PRICE_PER_KM) +
            (duration_min * self.YANGO_PRICE_PER_MIN)
        )
        return round(yango_price, 0)
    
    def get_margin_for_distance(self, distance_km: float) -> float:
        """
       Obtenir la marge de profit appropriée pour une distance donnée.
        
        Args:
            distance_km: Distance en kilomètres
        
        Returns:
            Renvoie la marge de profit en décimal (exemple: 0.15 pour 15%)
        """
        for (min_dist, max_dist), margin in self.MARGIN_TIERS.items():
            if min_dist <= distance_km <= max_dist:
                return margin
        return 0.28  # Default to highest margin for very long distances
    
    def calculate_base_cost(self, distance_km: float, duration_min: float = None) -> float:
        """
        Calcule le coût d'opération de base pour notre app
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Temps de parcours en minutes
        
        Returns:
            Rourne le prix de base en franc congolais
        """
        if duration_min is None:
            duration_min = (distance_km / self.AVERAGE_SPEED_KMH) * 60
        
        fuel_cost = distance_km * self.FUEL_COST_PER_KM
        time_cost = duration_min * self.TIME_COST_PER_MIN
        
        return fuel_cost + time_cost
    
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
        Calcule notre prix compétitif à Yango avec 'DUAL VALUE PROPOSITION': voir aussi PPT et marketplace pour JC.
        
        BUSINESS MODEL:
        ===============
        Les motos surpassent les voitures (Yango) en termes de VITESSE pendant les heures de pointe.
        
        - Conditions normales (trafic ≤ 1 ET demande ≤ 1) :
          → Surpassent Yango en termes de PRIX (1 à 6 % moins cher)
          → Proposition de valeur : « Moins cher que les voitures »
        
        - Conditions heures de pointe (trafic > 1 OU demande > 1) :
          → Surpassent Yango en termes de VITESSE (plus rapides dans le trafic)
          → Permettent une augmentation des prix pouvant atteindre 15 % par rapport à Yango
          → Proposition de valeur : « Plus rapides que les voitures, prix raisonnables »
        
        Stratégie : prix réduits par rapport à Yango dans des conditions normales,
        mais augmentation des prix autorisée pendant les heures de pointe (les motos sont plus rapides).
        - Explications supplémentaires sur PPT pour JC
        - Visualiser Market place avec détail supplémentaire sur business model : https://wewa-market-place.netlify.app
        
        Args:
            distance_km: Distance en kilomètres
            duration_min: Temps de parcours en minutes (estimatée si ce n'est donné)
            traffic_condition: conditions trafic ('light', 'normal', 'moderate', 'heavy', 'peak')
            demand_level: Demande ('low', 'normal', 'medium', 'high', 'surge')
            ensure_beat_yango: Si vrai, plus compétitif que Yango en conditions NORLMALES SEULEMENT
            target_discount_pct: Objectif de compétitivité vs Yango (3% moins cher)
        
        Returns:
            Retoune un dictionnaire de pricing avec marqueur surge_applied (quand on cap (contrôle) à max 15%)
        """
        if duration_min is None:
            duration_min = (distance_km / self.AVERAGE_SPEED_KMH) * 60
        
        # On calcule d'abord le prix de Yango avec la function définie plus haut
        yango_price = self.calculate_yango_price(distance_km, duration_min)
        
        # Calcul prix de base pour notre app
        base_cost = self.calculate_base_cost(distance_km, duration_min)
        
        # Extraction de la marge de profit pour la distance en cours
        target_margin = self.get_margin_for_distance(distance_km)
        
        # Strategie: Prix ciblé incluant notre rabais de 3% par rapprt à Yango vs Yango, adjusté aux trafic et demande
        base_discount = target_discount_pct / 100
        our_base_price = yango_price * (1 - base_discount)
        
        # Application du traffic multiplier (augmente en cas de congestion)
        traffic_mult = self.TRAFFIC_MULTIPLIERS.get(traffic_condition, 1.0)
        
        # Application du demand multiplier (augmente en cas de demande élevée)
        demand_mult = self.DEMAND_MULTIPLIERS.get(demand_level, 1.0)
        
        # effet combiné des multipliers (mais PAS contrôlé pour ne pas dépasser Yango de plus de 15%)
        combined_mult = ((traffic_mult - 1.0) * 0.5 + 1.0) * ((demand_mult - 1.0) * 0.5 + 1.0)
        our_price = our_base_price * combined_mult
        
        # Enregistrer le prix avant control (uncapped price)
        uncapped_price = our_price
        
        # Application du surge cap: Ne jamais dépasser le prix de base de Yango de plus de 15%
        surge_cap = yango_price * self.SURGE_CAP_MULTIPLIER
        cap_applied = False
        surge_applied = False  # Pour vérifier si on est en mode surge (prix en conditions extrêmes)
        
        # Définissons d'abord une fonction pour vérifier si on est en conditions normales 
        # Normal: light/normal traffic ET low/normal demand
        # Pointe: moderate/heavy/peak traffic OU medium/high/surge demand
        is_normal_conditions = (
            traffic_condition in ['light', 'normal'] and 
            demand_level in ['low', 'normal']
        )
        
        if our_price > surge_cap:
            our_price = surge_cap
            cap_applied = True
            surge_applied = True  # On a atteint le surge cap
        
        # Logique de compétitivité vs Yango (Dual Value Proposition) - application globale de notre business model
        if is_normal_conditions:
            # Conditions normales: TOUJOURS battre Yango (au moins 1% moins cher)
            if ensure_beat_yango and our_price >= yango_price:
                our_price = yango_price * 0.99
                cap_applied = True
                surge_applied = False  # Pas de surge (conditions normales), on doit toujours être plus compétitif
        else:
            # Conditions extrêmes: Permettre un prix plus élevé que Yango jusqu'à 15%
            # On est plus fort que Yango sur la vitesse (Motos naviguent plus facilement en cas de congestion)
            # Surge cap déjà appliqué (lignes 237-240)
            if our_price > yango_price:
                surge_applied = True  # Nos tarifs dépassent Yango (surge pricing)
        
        # Enfin s'assurer que nous avons une marge de profiit de minimum 5%
        min_acceptable_price = base_cost * 1.05  # Minimum 5% marge
        if our_price < min_acceptable_price:
            our_price = min_acceptable_price
        
        # Arrondir aux 10 CDF les plus proches pour meilleure présentation
        our_price = round(our_price / 10) * 10
        uncapped_price = round(uncapped_price / 10) * 10
        
        # Calcul des écarts par rapport à Yango
        savings_cdf = yango_price - our_price
        savings_pct = (savings_cdf / yango_price) * 100 if yango_price > 0 else 0 # pourcentage d'écart
        
        # Calculate de la marge de profit réelle réalisée
        actual_margin_cdf = our_price - base_cost
        actual_margin_pct = (actual_margin_cdf / our_price) * 100 if our_price > 0 else 0
        
        # Explication du business model  (pour tableau) - Texte entre guillemets à traduire en français si vous le souhaitez
        if is_normal_conditions:
            business_model = "Beat on PRICE: Cheaper than Yango (cars)"
            value_prop = "price"
        else:
            if surge_applied:
                business_model = "Beat on SPEED: Faster than cars, surge pricing active"
                value_prop = "speed_surge"
            else:
                business_model = "Beat on SPEED: Faster than cars, competitive pricing"
                value_prop = "speed_price"
        
        result = {
            'distance_km': distance_km,
            'duration_min': round(duration_min, 1),
            'base_cost': round(base_cost, 0),
            'target_margin_pct': target_margin * 100,
            'traffic_condition': traffic_condition,
            'traffic_multiplier': traffic_mult,
            'demand_level': demand_level,
            'demand_multiplier': demand_mult,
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
        
        self.pricing_history.append(result)
        return result
  
#BACHIR AU DEVELOPPEUR : LA PARTIE QUI SUIT CONCERNE SURTOUT L'EVALUATION DE LA METHODE DE PRICING AVEC DIFFERENTS SCENARIOS....PAS NECESSAIRE POUR LE CALCUL DU PRIX

    def get_traffic_for_time(self, hour: int, is_weekend: bool = False) -> str:
        """
        Extraction des patterns de trafic en fonction de l'heure de la journée.
        
        Args:
            hour: Heure de la journée (0-23)
            is_weekend: si on est en weekend
        
        Returns:
            Chaîne de caractères sur les conditions du trafic
        """
        current_time = time(hour, 0)
        
        # Le trafic est généralement plus fluide les weekend
        if is_weekend:
            if 6 <= hour < 12:
                return 'light'
            elif 12 <= hour < 18:
                return 'normal'
            else:
                return 'light'
        
        # Patterns de trafic en semaine
        for period_name, (start_time, end_time, traffic) in self.TIME_TRAFFIC_MAP.items():
            if start_time < end_time:
                if start_time <= current_time < end_time:
                    return traffic
            else:  # Gérer le passage à minuit
                if current_time >= start_time or current_time < end_time:
                    return traffic
        
        return 'normal'
    
    def generate_pricing_table(self, max_distance: int = 25) -> pd.DataFrame:
        """
        Génère une tableau complet des prix en fonction de la distance allant de 1 à max_distance km.
        Pour la visualisation des résultats
        
        Args:
            max_distance: Maximum distance en km
        
        Returns:
            DataFrame avec comparaison des pricing
        """
        data = []
        
        for distance in range(1, max_distance + 1):
            # Calcul pour conditions normales
            normal_pricing = self.calculate_our_price(
                distance,
                traffic_condition='normal',
                demand_level='normal'
            )
            
            # Calcul pour heures de pointe
            peak_pricing = self.calculate_our_price(
                distance,
                traffic_condition='peak',
                demand_level='medium'
            )
            
            # Calcul pour surge - condidions extrêmes
            surge_pricing = self.calculate_our_price(
                distance,
                traffic_condition='heavy',
                demand_level='surge'
            )
            
            data.append({
                'Distance (km)': distance,
                'Duration (min)': normal_pricing['duration_min'],
                'Base Cost': normal_pricing['base_cost'],
                'Margin Tier': f"{normal_pricing['target_margin_pct']:.0f}%",
                'Yango Price': normal_pricing['yango_price'],
                'Surge Cap (15%)': normal_pricing['surge_cap'],
                'Our Price (Normal)': normal_pricing['our_price'],
                'Normal Value Prop': normal_pricing['business_model_explanation'],
                'Normal Surge?': 'Yes' if normal_pricing['surge_applied'] else 'No',
                'Savings (CDF)': normal_pricing['savings_cdf'],
                'Savings (%)': f"{normal_pricing['savings_pct']:.1f}%",
                'Our Price (Peak)': peak_pricing['our_price'],
                'Peak Value Prop': peak_pricing['business_model_explanation'],
                'Peak Surge?': 'Yes' if peak_pricing['surge_applied'] else 'No',
                'Peak Savings': peak_pricing['yango_price'] - peak_pricing['our_price'],
                'Our Price (Surge)': surge_pricing['our_price'],
                'Surge Value Prop': surge_pricing['business_model_explanation'],
                'Surge Applied?': 'Yes' if surge_pricing['surge_applied'] else 'No',
                'Surge Uncapped': surge_pricing['uncapped_price'],
                'Surge Savings': surge_pricing['yango_price'] - surge_pricing['our_price'],
                'Beats Yango (Normal)': 'Yes' if normal_pricing['beats_yango'] else 'No',
                'Beats Yango (Peak)': 'Yes' if peak_pricing['beats_yango'] else 'No',
                'Beats Yango (Surge)': 'Yes' if surge_pricing['beats_yango'] else 'No'
            })
        
        return pd.DataFrame(data)
    
    def generate_scenario_analysis(self, distances: List[int] = None) -> pd.DataFrame:
        """
        Générer une analyse détailée du prix.
        
        Args:
            distances: Liset des distances à analyser (distances clés par défaut, si aucune distance n'est spécifiée)
        
        Returns:
            DataFrame avec comparaison de scénarios
        """
        if distances is None:
            distances = [2, 5, 10, 15, 20, 25] #distances clés par défaut
        
        scenarios = []
        
        for distance in distances:
            for traffic in ['light', 'normal', 'heavy', 'peak']:
                for demand in ['low', 'normal', 'high', 'surge']:
                    pricing = self.calculate_our_price(
                        distance,
                        traffic_condition=traffic,
                        demand_level=demand
                    )
                    
                    scenarios.append({
                        'Distance': distance,
                        'Traffic': traffic.title(),
                        'Demand': demand.title(),
                        'Scenario': f"{traffic.title()}/{demand.title()}",
                        'Normal Conditions?': 'Yes' if pricing['is_normal_conditions'] else 'No',
                        'Uncapped Price': pricing['uncapped_price'],
                        'Surge Cap (15%)': pricing['surge_cap'],
                        'Cap Applied?': 'Yes' if pricing['cap_applied'] else 'No',
                        'Surge Applied?': 'Yes' if pricing['surge_applied'] else 'No',
                        'Final Price': pricing['our_price'],
                        'Yango Price': pricing['yango_price'],
                        'Savings': pricing['savings_cdf'],
                        'Savings %': pricing['savings_pct'],
                        'Margin %': pricing['actual_margin_pct'],
                        'Beats Yango': pricing['beats_yango'],
                        'Value Proposition': pricing['value_proposition'],
                        'Business Model': pricing['business_model_explanation']
                    })
        
        return pd.DataFrame(scenarios)
    
    def create_visualizations(self, output_dir: str = '.'):
        """
        Générer des visualisations avec comparaison de scenarios.
        Vous pouvez traduire les labels (entre guilemets en français)
        
        Args:
            output_dir: dossier pour sauvegarder les resultats / Je conseille de générer un dossier "outputs" séparé (vous pouvez l'apeler comme vous voulez)
        """
        # Generation de la data
        pricing_df = self.generate_pricing_table(25)
        
        # Génératio des figures avec sous-sections (subplots)
        fig = plt.figure(figsize=(16, 12))
        
        # 1. Diagramme de comparaison des prix
        ax1 = plt.subplot(2, 2, 1)
        distances = pricing_df['Distance (km)']
        ax1.plot(distances, pricing_df['Yango Price'], 'r-', linewidth=2.5, 
                label='Yango Price', marker='o', markersize=4)
        ax1.plot(distances, pricing_df['Our Price (Normal)'], 'g-', linewidth=2.5,
                label='Our Price (Normal)', marker='s', markersize=4)
        ax1.plot(distances, pricing_df['Our Price (Peak)'], 'b--', linewidth=2,
                label='Our Price (Peak)', marker='^', markersize=4)
        ax1.fill_between(distances, pricing_df['Our Price (Normal)'], 
                         pricing_df['Yango Price'], alpha=0.3, color='green',
                         label='Customer Savings')
        ax1.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Price (CDF)', fontsize=11, fontweight='bold')
        ax1.set_title('Price Comparison: Us vs Yango', fontsize=13, fontweight='bold')
        ax1.legend(loc='upper left', fontsize=9)
        ax1.grid(True, alpha=0.3)
        
        # 2. Diagramme d'affichage des écarts (savings ou épargnes réalisées par les clients)
        ax2 = plt.subplot(2, 2, 2)
        ax2.bar(distances, pricing_df['Savings (CDF)'], color='green', alpha=0.7,
               edgecolor='darkgreen', linewidth=1.5)
        ax2.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Customer Savings (CDF)', fontsize=11, fontweight='bold')
        ax2.set_title('How Much Customers Save vs Yango', fontsize=13, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Ajout des labels de valeurs sur les barres 
        for i, v in enumerate(pricing_df['Savings (CDF)']):
            ax2.text(distances.iloc[i], v + 20, f'{int(v)}', 
                    ha='center', va='bottom', fontsize=8, fontweight='bold')
        
        # 3. Analyse de la marge par distance
        ax3 = plt.subplot(2, 2, 3)
        margin_data = []
        for _, row in pricing_df.iterrows():
            margin_pct = ((row['Our Price (Normal)'] - row['Base Cost']) / 
                         row['Our Price (Normal)']) * 100
            margin_data.append(margin_pct)
        
        colors = ['#90EE90' if d <= 3 else '#FFA500' if d <= 6 else 
                 '#FFD700' if d <= 10 else '#FF6347' if d <= 15 else '#8B0000'
                 for d in distances]
        
        ax3.bar(distances, margin_data, color=colors, alpha=0.7,
               edgecolor='black', linewidth=1.5)
        ax3.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Profit Margin (%)', fontsize=11, fontweight='bold')
        ax3.set_title('Our Profit Margins by Distance Tier', fontsize=13, fontweight='bold')
        ax3.axhline(y=10, color='gray', linestyle='--', alpha=0.5, label='10% (Tier 1)')
        ax3.axhline(y=20, color='gray', linestyle='--', alpha=0.5, label='20% (Tier 3)')
        ax3.legend(fontsize=8)
        ax3.grid(True, alpha=0.3, axis='y')
        
        # 4. Pourcentage d'écarts (savings)
        ax4 = plt.subplot(2, 2, 4)
        savings_pct = [float(str(x).rstrip('%')) for x in pricing_df['Savings (%)']]
        ax4.plot(distances, savings_pct, 'b-', linewidth=3, marker='o', markersize=6,
                markerfacecolor='orange', markeredgecolor='blue', markeredgewidth=2)
        ax4.fill_between(distances, savings_pct, alpha=0.3, color='blue')
        ax4.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax4.set_ylabel('Savings Percentage (%)', fontsize=11, fontweight='bold')
        ax4.set_title('Customer Savings % vs Yango', fontsize=13, fontweight='bold')
        ax4.axhline(y=3, color='green', linestyle='--', linewidth=2, 
                   label='Target: 3% Savings', alpha=0.7)
        ax4.legend(fontsize=9)
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/price_comparison_charts.png', dpi=300, bbox_inches='tight')
        print(f"✓ Sauvegardé: {output_dir}/price_comparison_charts.png")
        plt.close()
        
        # Heatmap des scénarios
        self._create_scenario_heatmap(output_dir)
    
    def _create_scenario_heatmap(self, output_dir: str):
        """ Heatmap des écarts sur differents scenarios."""
        scenarios_df = self.generate_scenario_analysis([5, 10, 15, 20])
        
        # Pivot pour heatmap
        pivot_data = scenarios_df.pivot_table(
            values='Savings %',
            index='Traffic',
            columns=['Distance', 'Demand'],
            aggfunc='mean'
        )
        
        fig, ax = plt.subplots(figsize=(16, 6))
        sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='RdYlGn',
                   center=3, vmin=0, vmax=6, cbar_kws={'label': 'Savings %'},
                   ax=ax, linewidths=0.5)
        ax.set_title('Savings % Across Different Scenarios (With 15% Surge Cap)', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Distance & Demand Level', fontsize=11, fontweight='bold')
        ax.set_ylabel('Traffic Condition', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/scenario_heatmap.png', dpi=300, bbox_inches='tight')
        print(f"✓ Sauvegardé: {output_dir}/scenario_heatmap.png")
        plt.close()
    
    def create_surge_cap_analysis(self, output_dir: str = '.'):
        """Visualszation affichant les surge cap effects."""
        # Générer des scnéraios pour différentes distances en conditions extrêmes
        distances = [2, 5, 10, 15, 20, 25]
        
        # Tester toutes les 5x5 combinaisons trafic/demande 
        traffic_levels = ['light', 'normal', 'moderate', 'heavy', 'peak']
        demand_levels = ['low', 'normal', 'medium', 'high', 'surge']
        
        fig, axes = plt.subplots(2, 2, figsize=(18, 12))
        
        # 1. Heatmap de l'application du surge cap (par trafic et par demande)
        ax1 = axes[0, 0]
        cap_matrix = []
        for traffic in traffic_levels:
            row = []
            for demand in demand_levels:
                # Calcul pour 10km comme distance de référence
                pricing = self.calculate_our_price(10, traffic_condition=traffic, demand_level=demand)
                row.append(1 if pricing['cap_applied'] else 0)
            cap_matrix.append(row)
        
        sns.heatmap(cap_matrix, annot=True, fmt='d', cmap='RdYlGn_r', 
                   xticklabels=[d.title() for d in demand_levels],
                   yticklabels=[t.title() for t in traffic_levels],
                   cbar_kws={'label': 'Cap Applied (1=Yes, 0=No)'},
                   ax=ax1, linewidths=1, vmin=0, vmax=1)
        ax1.set_title('When Does Surge Cap Apply? (10km trips)', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Demand Level', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Traffic Condition', fontsize=11, fontweight='bold')
        
        # 2. Impact du prix: Uncapped vs Capped
        ax2 = axes[0, 1]
        extreme_scenarios = []
        for distance in distances:
            # Heure de pointe + demande extrême (condidions les plus extrêmes)
            pricing = self.calculate_our_price(distance, traffic_condition='peak', demand_level='surge')
            extreme_scenarios.append(pricing)
        
        x_pos = np.arange(len(distances))
        width = 0.35
        
        uncapped_prices = [s['uncapped_price'] for s in extreme_scenarios]
        capped_prices = [s['our_price'] for s in extreme_scenarios]
        yango_prices = [s['yango_price'] for s in extreme_scenarios]
        
        ax2.bar(x_pos - width, uncapped_prices, width, label='Uncapped Price', color='red', alpha=0.7)
        ax2.bar(x_pos, capped_prices, width, label='Capped Price (Our Price)', color='green', alpha=0.7)
        ax2.plot(x_pos, yango_prices, 'b-o', linewidth=2.5, label='Yango Price', markersize=8)
        
        ax2.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Price (CDF)', fontsize=11, fontweight='bold')
        ax2.set_title('Surge Cap Impact: Peak Traffic + Surge Demand', fontsize=12, fontweight='bold')
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(distances)
        ax2.legend(fontsize=9)
        ax2.grid(True, alpha=0.3, axis='y')
        
        # 3. Améliorations des écart avec les cap
        ax3 = axes[1, 0]
        savings_without_cap = [(yango_prices[i] - uncapped_prices[i]) for i in range(len(distances))]
        savings_with_cap = [(yango_prices[i] - capped_prices[i]) for i in range(len(distances))]
        
        ax3.plot(distances, savings_without_cap, 'r--o', linewidth=2, label='Without Cap (Loss)', markersize=6)
        ax3.plot(distances, savings_with_cap, 'g-o', linewidth=2.5, label='With Cap (Savings)', markersize=8)
        ax3.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.5)
        ax3.fill_between(distances, savings_with_cap, 0, alpha=0.3, color='green')
        
        ax3.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Customer Savings vs Yango (CDF)', fontsize=11, fontweight='bold')
        ax3.set_title('Customer Benefit: Cap Ensures Competitiveness', fontsize=12, fontweight='bold')
        ax3.legend(fontsize=9)
        ax3.grid(True, alpha=0.3)
        
        # 4. Taux d'application des cap par distance
        ax4 = axes[1, 1]
        cap_rates = []
        for distance in distances:
            total_scenarios = 0
            capped_scenarios = 0
            for traffic in traffic_levels:
                for demand in demand_levels:
                    pricing = self.calculate_our_price(distance, traffic_condition=traffic, demand_level=demand)
                    total_scenarios += 1
                    if pricing['cap_applied']:
                        capped_scenarios += 1
            cap_rates.append((capped_scenarios / total_scenarios) * 100)
        
        bars = ax4.bar(distances, cap_rates, color='orange', alpha=0.7, edgecolor='darkorange', linewidth=2)
        ax4.set_xlabel('Distance (km)', fontsize=11, fontweight='bold')
        ax4.set_ylabel('Cap Application Rate (%)', fontsize=11, fontweight='bold')
        ax4.set_title('How Often Does Cap Apply? (Across 25 Scenarios)', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')
        
        # ajout des labels de valeurs sur les barres
        for i, (d, rate) in enumerate(zip(distances, cap_rates)):
            ax4.text(d, rate + 1, f'{rate:.1f}%', ha='center', va='bottom', 
                    fontsize=9, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/surge_cap_analysis.png', dpi=300, bbox_inches='tight')
        print(f"✓ Sauvegardé: {output_dir}/surge_cap_analysis.png")
        plt.close()


def main():
    """Fonction d'éxecution principale."""
    print("=" * 70)
    print("MODEL DE TARIFICATION COMPETITIF A YANGO")
    print("Strategie orientée clients")
    print("=" * 70)
    print()
    
    # Initialiser la calculatrice de prix
    calculator = YangoCompetitivePricing()
    
    # Génération du tableau de pricing
    print("Génération du tableau complet de pricing (1-25 km)...")
    pricing_table = calculator.generate_pricing_table(25)
    
    # Sauvegarder en format CSV
    output_file = 'output/pricing_vs_yango.csv'
    pricing_table.to_csv(output_file, index=False)
    print(f"✓ sauvegardé: {output_file}")
    print()
    
    # Affichage des comparaisons
    print("COMPARAISON DES PRIX CLES:")
    print("-" * 70)
    key_distances = [2, 5, 10, 15, 20, 25]
    for dist in key_distances:
        row = pricing_table[pricing_table['Distance (km)'] == dist].iloc[0]
        print(f"{dist:2d} km: Notre prix: {row['Our Price (Normal)']:>6.0f} CDF | "
              f"Yango: {row['Yango Price']:>6.0f} CDF | "
              f"Epargne: {row['Savings (CDF)']:>5.0f} CDF ({row['Savings (%)']:>5s})")
    print()
    
    # Générer l'analyse des scénarios
    print("Génération de l'analyse des scénarios...")
    scenarios = calculator.generate_scenario_analysis()
    scenarios_file = 'output/scenario_analysis.csv'
    scenarios.to_csv(scenarios_file, index=False)
    print(f"✓ sauvegardé: {scenarios_file}")
    print()
    
    # Calcul des statistics avec intervales spécifiques (70/30 pour normal/surge)
    print("ANALYSE DE NOTRE DUAL VALUE PROPOSITION (EPARGNE/VITESSE):")
    print("=" * 70)
    total_scenarios = len(scenarios)
    winning_scenarios = len(scenarios[scenarios['Beats Yango'] == True])
    
    # Separer normales vs extrêmes conditions
    # Normal: light/normal traffic ET low/normal demand
    scenarios['Is_Normal_Condition'] = (
        (scenarios['Traffic'].str.lower().isin(['light', 'normal'])) & 
        (scenarios['Demand'].str.lower().isin(['low', 'normal']))
    )
    
    normal_scenarios = scenarios[scenarios['Is_Normal_Condition'] == True]
    peak_scenarios = scenarios[scenarios['Is_Normal_Condition'] == False]
    
    # Calcul des moyennes pour chaque type de condition
    normal_avg_cdf = normal_scenarios['Savings'].mean() if len(normal_scenarios) > 0 else 0
    normal_avg_pct = normal_scenarios['Savings %'].mean() if len(normal_scenarios) > 0 else 0
    peak_avg_cdf = peak_scenarios['Savings'].mean() if len(peak_scenarios) > 0 else 0
    peak_avg_pct = peak_scenarios['Savings %'].mean() if len(peak_scenarios) > 0 else 0
    
    # Calcul des moyennes pondérées avec un mixage condidions Normal/extrême réaliste (70% normal, 30% peak)
    REALISTIC_NORMAL_MIX = 0.70
    REALISTIC_PEAK_MIX = 0.30
    weighted_avg_cdf = (normal_avg_cdf * REALISTIC_NORMAL_MIX) + (peak_avg_cdf * REALISTIC_PEAK_MIX)
    weighted_avg_pct = (normal_avg_pct * REALISTIC_NORMAL_MIX) + (peak_avg_pct * REALISTIC_PEAK_MIX)
    
    # Tous les scénarios (poinds égaux pour référence seulement)
    all_scenarios_avg_cdf = scenarios['Savings'].mean()
    all_scenarios_avg_pct = scenarios['Savings %'].mean()
    
    print(f"Total scenari analysés: {total_scenarios}")
    print(f"  - Conditions normales: {len(normal_scenarios)} scenari ({len(normal_scenarios)/total_scenarios*100:.1f}%)")
    print(f"  - Conditions extrêmes: {len(peak_scenarios)} scenari ({len(peak_scenarios)/total_scenarios*100:.1f}%)")
    print()
    
    print("SUBDIVISION DES SCENARI:")
    print("-" * 70)
    print(f"CONDITIONS NORMALES (Light/Normal Traffic + Low/Normal Demand):")
    print(f"   Value Proposition: Bat Yango sur le PRIX (moins cher que les voitures)")
    print(f"   Moyenes épargnes clients: {normal_avg_cdf:.0f} CDF ({normal_avg_pct:.2f}%)")
    print(f"   Scenari: {len(normal_scenarios)} ({len(normal_scenarios)/total_scenarios*100:.1f}% des scenari testés)")
    print()
    
    print(f"CONDITIONS EXTREMES (Moderate/Heavy/Peak Traffic OR Medium/High/Surge Demand):")
    print(f"   Value Proposition: Bat Yango sur la VITESSE (plus rapide que les voitures, prix compétitifs)")
    print(f"   Moyenes épargnes clients (négatifs): {peak_avg_cdf:.0f} CDF ({peak_avg_pct:.2f}%)")
    print(f"   Note: Prix des pointes peuvent être appliqués mais limités à 15% de plus")
    print(f"   Scenari: {len(peak_scenarios)} ({len(peak_scenarios)/total_scenarios*100:.1f}% des scenari testés)")
    print()
    
    print("PROJECTIONS REALISTES DU BUSINESS MODEL :")
    print("-" * 70)
    print(f"Mixage de déplacements prévus: {REALISTIC_NORMAL_MIX*100:.0f}% conditions normales, {REALISTIC_PEAK_MIX*100:.0f}% conditions extrêmes")
    print(f"Moyenne pondérée des épargnes des clients: {weighted_avg_cdf:.0f} CDF ({weighted_avg_pct:.2f}%)")
    print()
    print(f"✓ Le client épargne de l'argent en conditions normales: {normal_avg_pct:.2f}% moins cher")
    print(f"✓ Le client gagne du temps en conditions extrêmes: {peak_avg_pct:.2f}% difference de prix")
    print(f"✓ value proposition globale: {weighted_avg_pct:.2f}% moyenne d'écart")
    print("\nCette valeur est à titre conservatif car nous comparons nos conditions extrêmes à la tarification normale de Yango")
    print(f"C'est donc une bonne nouvelle que nos conditions extrêmes ne dépassement le tarif normal de Yango que de: {weighted_avg_pct:.2f}% ")
    print("En plus de value proposition (proposition de valeur) sur la rapidité en conditions extrêmes. ")
    
    print()
    
    print("STATISTIQUES ADDITIONNELLES:")
    print("-" * 70)
    print(f"Scenari où nous battons Yango: {winning_scenarios} ({winning_scenarios/total_scenarios*100:.1f}%)")
    print(f"Max épargnes: {scenarios['Savings'].max():.0f} CDF ({scenarios['Savings %'].max():.2f}%)")
    print()
    
    print("REMARQUE SUR LES MOYENNES:")
    print("-" * 70)
    print(f"En réalité, on se projette sur {REALISTIC_NORMAL_MIX*100:.0f}% conditions normales.")
    print(f"Utiliser les moyennes pondérées ({weighted_avg_pct:.2f}%) pour les projections.")
    print()
    
    # Génération des visualisations
    print("Génération des visualisations...")
    calculator.create_visualizations('output') #tout enregistrer dans le dossier "output"
    print()
    
    
    # Génération analyse du surge cap
    print("Génération analyse du surge cap...")
    calculator.create_surge_cap_analysis('output')
    print()
    print("-" * 70)
    total_with_cap = len(scenarios[scenarios['Cap Applied?'] == 'Yes'])
    cap_rate = (total_with_cap / total_scenarios) * 100
    print(f"Scenari avec surge cap: {total_with_cap} / {total_scenarios} ({cap_rate:.1f}%)")
    
    # Protection contre les valeurs extrêmes
    extreme_scenario = calculator.calculate_our_price(10, traffic_condition='peak', demand_level='surge')
    print(f"\nScenario extrême (10km, Heure de pointe + Demane élevée):")
    print(f"  Prix non contrôlé: {extreme_scenario['uncapped_price']:.0f} CDF")
    print(f"  Prix contrôlé: {extreme_scenario['our_price']:.0f} CDF")
    print(f"  Prix Yango: {extreme_scenario['yango_price']:.0f} CDF")
    print(f"  Epargnes clients: {extreme_scenario['savings_cdf']:.0f} CDF vs payer Yango")
    print()
    
    # Export du pricing model en format JSON
    print("Export du pricing model en format JSON...")
    model_config = {
        'model_name': 'Yango Competitive Pricing with Surge Cap',
        'version': '2.0',
        'date_created': datetime.now().isoformat(),
        'surge_cap': {
            'enabled': True,
            'multiplier': calculator.SURGE_CAP_MULTIPLIER,
            'description': 'Prices never exceed 15% above Yango base price'
        },
        'yango_parameters': {
            'base_fare': calculator.YANGO_BASE_FARE,
            'price_per_km': calculator.YANGO_PRICE_PER_KM,
            'price_per_min': calculator.YANGO_PRICE_PER_MIN
        },
        'our_costs': {
            'fuel_per_km': calculator.FUEL_COST_PER_KM,
            'time_per_min': calculator.TIME_COST_PER_MIN
        },
        'margin_tiers': {
            '1-3 km': '10%',
            '4-6 km': '15%',
            '7-10 km': '20%',
            '11-15 km': '25%',
            '16+ km': '28%'
        },
        'traffic_multipliers': calculator.TRAFFIC_MULTIPLIERS,
        'demand_multipliers': calculator.DEMAND_MULTIPLIERS,
        'statistics': {
            'scenarios_analyzed': total_scenarios,
            'win_rate': f"{winning_scenarios/total_scenarios*100:.1f}%",
            'normal_conditions': {
                'count': len(normal_scenarios),
                'percentage': f"{len(normal_scenarios)/total_scenarios*100:.1f}%",
                'avg_savings_cdf': round(normal_avg_cdf, 0),
                'avg_savings_pct': round(normal_avg_pct, 2),
                'value_proposition': 'Beat on PRICE (cheaper than cars)'
            },
            'peak_conditions': {
                'count': len(peak_scenarios),
                'percentage': f"{len(peak_scenarios)/total_scenarios*100:.1f}%",
                'avg_savings_cdf': round(peak_avg_cdf, 0),
                'avg_savings_pct': round(peak_avg_pct, 2),
                'value_proposition': 'Beat on SPEED (faster than cars)'
            },
            'weighted_average': {
                'trip_mix': f"{REALISTIC_NORMAL_MIX*100:.0f}% normal, {REALISTIC_PEAK_MIX*100:.0f}% peak",
                'avg_savings_cdf': round(weighted_avg_cdf, 0),
                'avg_savings_pct': round(weighted_avg_pct, 2),
                'note': 'Use this for business projections'
            },
            'all_scenarios_equal_weight': {
                'avg_savings_cdf': round(all_scenarios_avg_cdf, 0),
                'avg_savings_pct': round(all_scenarios_avg_pct, 2),
                'note': 'For reference only - not realistic trip mix'
            },
            'cap_application_rate': f"{cap_rate:.1f}%",
            'scenarios_capped': total_with_cap
        }
    }
    
    config_file = 'output/pricing_model_config.json' #pricing model en format JSON sauvegardé dans le dossier "output"
    with open(config_file, 'w') as f:
        json.dump(model_config, f, indent=2)
    print(f"✓ Sauvegardé: {config_file}")
    print()
    
    print("=" * 70)
    print("✓ MODEL DE PRICING COMPETITIF COMPLET")
    print("=" * 70)
    print()
    print("SOMMAIRE DU BUSINESS MODEL:")
    print(f"  • Conditions normales : épargne {normal_avg_pct:.2f}% vs Yango (avantage PRIX)")
    print(f"  • Conditions extrêmtes : épargne {peak_avg_pct:.2f}% vs Yango (avantage RAPIDITE/TEMPS)")
    print(f"  • Moyenne pondérée des épargnes: {weighted_avg_pct:.2f}% d'épargne")
    print()
    print("Value Proposition:")
    print("  ✓ Moins cher que les voitures en conditions normales")
    print("  ✓ Plus rapide que les voitures en conditons extrêmes")
    print("  ✓ Prix plafonné à maximum 15% plus cher que Yango pour protéger le business model")
    print("  ✓ Même nos tarifs en conditions extrêmes sont compétitifs par rapport au prix de base de Yango!")
    print()


if __name__ == '__main__':
    main()
