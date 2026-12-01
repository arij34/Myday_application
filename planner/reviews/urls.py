from django.urls import path

from . import views

urlpatterns = [
    path("bilan/", views.weekly_bilan, name="bilan"),
    path("bilan/<str:week>/", views.weekly_bilan, name="bilan_week"),
    path("bilan-mensuel/", views.monthly_bilan, name="bilan_mensuel"),
    path("bilan-mensuel/<str:month>/", views.monthly_bilan, name="bilan_mensuel_month"),
]