"""referencecloud URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from referencecloud.apps.accounts.views import confirm_user
from rest_framework import permissions

from referencecloud.apps.accounts import urls as account_urls
from referencecloud.apps.company import urls as company_urls
from referencecloud.apps.customerassets import urls as customer_assets_urls
from referencecloud.apps.customers import urls as customer_urls
from referencecloud.apps.referencepages import urls as referencepages_urls
from referencecloud.apps.notifications import urls as notifications_urls

from referencecloud.apps.referencepages.views import ReferencePageRetrieveAPIView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("registration/confirm-user/<str:key>/", confirm_user),
    path("api/v1/accounts/", include(account_urls)),
    path("api/v1/company/", include(company_urls)),
    path("api/v1/customers/", include(customer_urls)),
    path("api/v1/customerassets/", include(customer_assets_urls)),
    path("api/v1/referencepages/", include(referencepages_urls)),
    path("api/v1/notifications/", include(notifications_urls)),
    path("api/v1/page/<str:referencepage_id>/", ReferencePageRetrieveAPIView.as_view()),
]

schema_view = get_schema_view(
    openapi.Info(
        title="ReferenceCloud API",
        default_version="v1",
        description="Backend Apis for ReferenceCloud",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

if settings.DEBUG:
    # django debug toolbar
    urlpatterns += [
        path("__debug__/", include("debug_toolbar.urls")),
        path(
            "docs/",
            schema_view.with_ui("swagger", cache_timeout=0),
            name="schema-swagger-ui",
        ),
    ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
