from django.urls import path

from . import views

urlpatterns = [
    path('', views.PokemonListView.as_view(), name='pokemon_list'),
    path('pokemon/<int:number>/', views.PokemonDetailView.as_view(), name='pokemon_detail'),
]
