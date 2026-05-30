from django.urls import path

from access import views

urlpatterns = [
    path('rules/', views.rules_list),
    path('rules/<int:pk>/', views.rule_detail),
    path('rules/create/', views.create_rule),
    path('rules/<int:pk>/update/', views.update_rule),
    path('rules/<int:pk>/delete/', views.delete_rule),
]
