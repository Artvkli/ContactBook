from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    HowMetViewSet,
    ContactViewSet,
    PhoneViewSet,
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"how-mets", HowMetViewSet, basename="howmet")
router.register(r"contacts", ContactViewSet, basename="contact")
router.register(r"phones", PhoneViewSet, basename="phone")

urlpatterns = router.urls
