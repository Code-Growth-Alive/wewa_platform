# Generated manually
from django.db import migrations, models


def populate_usernames(apps, schema_editor):
    """
    Populate username field for existing users using their phone numbers
    """
    User = apps.get_model('users', 'User')
    HistoricalUser = apps.get_model('users', 'HistoricalUser')
    
    # Populate User table
    for user in User.objects.all():
        # Use phone as username for existing users
        user.username = user.phone
        user.save()
    
    # Populate HistoricalUser table
    for hist_user in HistoricalUser.objects.all():
        # Use phone as username for existing historical records
        hist_user.username = hist_user.phone
        hist_user.save()


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_historicaluser_historicalcustomer_historicaldriver_and_more'),
    ]

    operations = [
        # Step 1: Add username field without unique constraint
        migrations.AddField(
            model_name='historicaluser',
            name='username',
            field=models.CharField(db_index=True, max_length=150, null=True, blank=True),
        ),
        migrations.AddField(
            model_name='user',
            name='username',
            field=models.CharField(max_length=150, null=True, blank=True),
        ),
        
        # Step 2: Populate username for existing users
        migrations.RunPython(populate_usernames, reverse_code=migrations.RunPython.noop),
        
        # Step 3: Make username unique and required
        migrations.AlterField(
            model_name='user',
            name='username',
            field=models.CharField(max_length=150, unique=True),
        ),
        migrations.AlterField(
            model_name='historicaluser',
            name='username',
            field=models.CharField(db_index=True, max_length=150),
        ),
        
        # Step 4: Make email optional
        migrations.AlterField(
            model_name='historicaluser',
            name='email',
            field=models.EmailField(blank=True, db_index=True, max_length=254, null=True),
        ),
        migrations.AlterField(
            model_name='user',
            name='email',
            field=models.EmailField(blank=True, max_length=254, null=True, unique=True),
        ),
    ]
