from django.urls import path

from . import views

urlpatterns = [
    path('', views.TeamListView.as_view(), name='team_list'),
    path('new/', views.TeamCreateView.as_view(), name='team_create'),
    path('add/', views.add_member, name='team_add_member'),
    path('<int:pk>/', views.TeamDetailView.as_view(), name='team_detail'),
    path('<int:pk>/rename/', views.TeamUpdateView.as_view(), name='team_rename'),
    path('<int:pk>/delete/', views.TeamDeleteView.as_view(), name='team_delete'),
    path('<int:pk>/remove/<int:slot>/', views.remove_member, name='team_remove_member'),
]
