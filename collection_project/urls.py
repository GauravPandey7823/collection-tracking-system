"""
URL configuration for collection_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from collection_app.views import*


urlpatterns = [
    path('admin/', admin.site.urls),
    path('',login_view,name='login'),
    path('dashboard/', dashboard, name='dashboard'),
    path('collection/',collection_form, name='collection_form'),
    path( "collection/list/",collection_list,name="collection_list"),
    path("collection/edit/<int:id>/", edit_collection, name="edit_collection"),
    path("collection/delete/<int:id>/",delete_collection,name="delete_collection"),
    path("reports/", report, name="report"),

    # EXPORT
    path("export/csv/", export_csv, name="export_csv"),
    path("export/excel/", export_excel, name="export_excel"),
    path('logout/', logout_view, name='logout'),
   
]

 
