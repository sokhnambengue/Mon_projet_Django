from mon_application.models import Etablissement,Categorie
from django.contrib.gis.utils import LayerMapping 
from pathlib import Path



layer_mapping = {
    "nom" : "DESIGNATIO"
    "categorie" : {"nom" : "DESCRIPTIF"},
    "geom" : "POINT" ,
    "commune" : {"nom": "CCRCA"},
}   
sante_shp = path(__file__).parent / 'data' / 'Sante_thies' / 'sante_thies.shp'
def run():


# creer les categories d'etablissements si elles n'existent pas
categories = ['Hopital prive' ,'Hopital public' , 'Centre de sante' , 'Centre medio social' , 'Poste de sante']
for category in categories:
    Categorie.objects.get_or_create(nom=category)
#charger les donnees des etablissements avec leurs categorie
print('Chargementdes etablissements de sante... ')
LayerMapping(Etablissemnet, sante_shp, Layer_mapping, transform=true) .save(strict=False)