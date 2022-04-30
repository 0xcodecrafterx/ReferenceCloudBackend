from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('customers', '0002_add_django_safe_delete'),
    ]

    operations = [
        migrations.CreateModel(
            name='Prospect',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('external_id', models.UUIDField(default=uuid.uuid4, editable=False, help_text='Can use this field for external communication.', unique=True)),
                ('created_at', models.DateTimeField(editable=False, help_text='The time this object was created.')),
                ('updated_at', models.DateTimeField(blank=True, help_text='The time this object was updated.', null=True)),
                ('is_active', models.BooleanField(default=True, help_text='Denotes if this object is active or not. Can be used for soft deletes.')),
                ('deleted_on', models.DateTimeField(blank=True, editable=False, help_text='The time this object was deleted.', null=True)),
                ('name', models.CharField(help_text='Customer name, max 255 chars', max_length=255)),
                ('universal_id', models.CharField(help_text='Universal id for the company. Helps to get company size and industry using LinkedIn API', max_length=255, unique=True)),
                ('logo_url', models.URLField(help_text='Logo url from the Rapid API.', max_length=500)),
                ('company_size', models.CharField(blank=True, max_length=64, null=True)),
                ('company_industry', models.CharField(blank=True, max_length=255, null=True)),
            ],
            options={
                'verbose_name': 'prospect',
                'verbose_name_plural': 'prospects',
            },
        ),
        migrations.AddField(
            model_name='customer',
            name='prospect',
            field=models.ForeignKey(blank=True, help_text='Prospect for this customer.', null=True, on_delete=django.db.models.deletion.CASCADE, related_name='related_customers', to='customers.prospect'),
        ),
    ]
