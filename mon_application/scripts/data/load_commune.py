from mon_application.models import Commune
from django.contrib.gis.utils import LayerMapping
from pathlib import Path


Layer_Mapping = {
    "nom": "NOM_COMM",
    "poly": "POLYGON",
}



communes_shp = Path(__file__).resolve().parent / 'data' / 'Com_dept_Thies' / 'Limites_communes_thies.shp'

def run():
    print('chargement des communes de thies..')
LayerMapping(Commune, communes_shp, Layer_Mapping, transform=True).save(strict=False)