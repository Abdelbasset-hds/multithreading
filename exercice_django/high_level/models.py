from django.db import models


class Station(models.Model):
    nom = models.CharField(max_length=100)

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
        }

    def json_extended(self):
        data = self.json()
        data["velos"] = [velo.json() for velo in self.velo_set.order_by("pk")]
        return data


class Velo(models.Model):
    nom = models.CharField(max_length=100)
    couleur = models.CharField(max_length=50)
    station = models.ForeignKey(Station, on_delete=models.CASCADE)

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "couleur": self.couleur,
            "station_id": self.station_id,
        }

    def json_extended(self):
        data = self.json()
        data["station"] = self.station.json()
        return data
