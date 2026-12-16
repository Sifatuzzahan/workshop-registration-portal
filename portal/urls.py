from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Workshop Portal Administration"
admin.site.site_title = "Workshop Portal Admin"
admin.site.index_title = "Manage workshops and registrations"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("workshops.urls")),
]
