from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("administracao/", admin.site.urls),
    path("", include("apps.labs.urls")),
    path("api/v1/", include("apps.labs.api.urls")),
    path("api/esquema/", SpectacularAPIView.as_view(), name="esquema"),
    path(
        "api/documentacao/",
        SpectacularSwaggerView.as_view(url_name="esquema"),
        name="documentacao_api",
    ),
]
