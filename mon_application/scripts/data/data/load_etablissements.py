
from pathlib import Path

from django.contrib.gis.gdal import DataSource
from django.contrib.gis.geos import Point
from django.db import transaction

from mon_application.models import Etablissement, Categorie, Commune


# Chemin du shapefile
sante_shp = (
    Path(__file__).resolve().parent
    / "Sante_thies"
    / "sante_thies.shp"
)


# Harmonisation des noms des communes
COMMUNES_CORRECTION = {
    "KEUR MOUSSA": "KEUR MOUSSEU (KEUR MOUSSA)",
    "TASSETE": "TASSETTE",
}


def run():
    print("Chargement des établissements de santé...")

    if not sante_shp.exists():
        raise FileNotFoundError(f"Shapefile introuvable : {sante_shp}")

    source = DataSource(str(sante_shp))
    layer = source[0]

    # Vérifier les champs nécessaires
    champs_requis = {
        "DESCRIPTIF",
        "DESIGNATIO",
        "CCRCA",
        "LONGITUDE",
        "LATITUDE",
    }

    if not champs_requis.issubset(set(layer.fields)):
        raise ValueError("Certains champs nécessaires sont absents du shapefile.")

    communes = {
        commune.nom.strip().upper(): commune
        for commune in Commune.objects.all()
    }

    categories_creees = 0
    etablissements_crees = 0
    etablissements_modifies = 0
    etablissements_ignores = 0

    with transaction.atomic():

        for feature in layer:

            nom = feature.get("DESIGNATIO")
            categorie_nom = feature.get("DESCRIPTIF")
            commune_nom = feature.get("CCRCA")

            if not nom or not categorie_nom or not commune_nom:
                etablissements_ignores += 1
                continue

            # Récupérer les coordonnées géographiques
            longitude = feature.get("LONGITUDE")
            latitude = feature.get("LATITUDE")

            if longitude is None or latitude is None:
                etablissements_ignores += 1
                continue

            try:
                longitude = float(longitude)
                latitude = float(latitude)
            except (TypeError, ValueError):
                etablissements_ignores += 1
                continue

            if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
                etablissements_ignores += 1
                continue

            # Créer ou récupérer la catégorie
            categorie, categorie_creee = Categorie.objects.get_or_create(
                nom=categorie_nom.strip()
            )

            if categorie_creee:
                categories_creees += 1

            # Harmoniser le nom de la commune
            commune_nom = commune_nom.strip().upper()
            commune_nom = COMMUNES_CORRECTION.get(
                commune_nom, commune_nom
            )

            commune = communes.get(commune_nom)

            if commune is None:
                print(f"Commune introuvable : {commune_nom}")
                etablissements_ignores += 1
                continue

            # Créer le point géographique en WGS 84
            geom = Point(longitude, latitude, srid=4326)

            # Éviter les doublons lors d'une nouvelle exécution
            etablissement, cree = Etablissement.objects.update_or_create(
                nom=nom.strip(),
                categorie=categorie,
                commune=commune,
                defaults={"geom": geom},
            )

            if cree:
                etablissements_crees += 1
            else:
                etablissements_modifies += 1

    print("Importation terminée !")
    print("Catégories créées :", categories_creees)
    print("Établissements créés :", etablissements_crees)
    print("Établissements mis à jour :", etablissements_modifies)
    print("Établissements ignorés :", etablissements_ignores)
    print("Total dans la base :", Etablissement.objects.count())
