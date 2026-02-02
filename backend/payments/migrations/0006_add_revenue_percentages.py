# Generated migration to add revenue percentage fields to PricingConfig

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payments', '0005_revenue_payment_link'),
    ]

    operations = [
        migrations.AddField(
            model_name='pricingconfig',
            name='driver_revenue_percentage',
            field=models.DecimalField(
                decimal_places=2,
                default=75.00,
                help_text='Pourcentage du revenu pour le chauffeur (ex: 75.00 = 75%)',
                max_digits=5
            ),
        ),
        migrations.AddField(
            model_name='pricingconfig',
            name='owner_revenue_percentage',
            field=models.DecimalField(
                decimal_places=2,
                default=15.00,
                help_text='Pourcentage du revenu pour le propriétaire (ex: 15.00 = 15%)',
                max_digits=5
            ),
        ),
        migrations.AddField(
            model_name='pricingconfig',
            name='platform_revenue_percentage',
            field=models.DecimalField(
                decimal_places=2,
                default=10.00,
                help_text='Pourcentage de commission pour la plateforme (ex: 10.00 = 10%)',
                max_digits=5
            ),
        ),
    ]
