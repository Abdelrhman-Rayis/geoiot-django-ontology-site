from django.urls import path

from . import views

urlpatterns = [
    path("", views.ontology_index, name="ontology-index"),
    path("terms.json", views.terms_json, name="ontology-terms-json"),
    path("ontology.ttl", views.ontology_ttl, name="ontology-ttl"),
    path("<slug:slug>/", views.term_detail, name="ontology-term-detail"),
]
