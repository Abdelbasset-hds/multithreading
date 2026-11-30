from django.http import JsonResponse
from django.views.generic import DetailView

from .models import Station, Velo


class StationDetailView(DetailView):
    model = Station

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(self.object.json(), **response_kwargs)


class VeloDetailView(DetailView):
    model = Velo

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(self.object.json(), **response_kwargs)


class ApiView(DetailView):
    model = Velo

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(self.object.json_extended(), **response_kwargs)
