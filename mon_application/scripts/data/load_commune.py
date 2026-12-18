
from mon_application.models import Commune
from django.contrib.gis.utils import LayerMapping
from pathlib import Path

commune_mapping = {
    "region": "REG",
    "departement": "DEPT",
    "nom": "NOM_COMM",
    "geom": "MULTIPOLYGON",
}

commune_shp = path(__file__).parent / 'data' / 'Com_Dept_thies' / 'Limites_communes_thies.shp'
def run():

def run():
    print("Chargement des communes de Thiès...")

    LayerMapping(Commune, str(commune_shp),commune_mapping,transform=True).save(strict=False)


