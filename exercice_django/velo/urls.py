from django.urls import path

from high_level.views import ApiView, StationDetailView, VeloDetailView


urlpatterns = [
    path("api/<int:pk>", ApiView.as_view(), name="api"),
    path("stations/<int:pk>/", StationDetailView.as_view(), name="station-detail"),
    path("velos/<int:pk>/", VeloDetailView.as_view(), name="velo-detail"),
]
