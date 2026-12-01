from django.db import migrations
import phonenumber_field.modelfields



class Migration(migrations.Migration):
    dependencies = [('friends','0001_initial'),]
    operations = [migrations.AlterField(model_name='profileuser', name='telephone',
    field = phonenumber_field.modelfields.PhoneNumberField(blank=True, max_length=128, null=True, region='CI'),),]
