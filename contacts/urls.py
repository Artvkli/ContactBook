from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    CityViewSet,
    HowMetViewSet,
    ContactViewSet,
    PhoneViewSet,
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"cities", CityViewSet, basename="city")
router.register(r"how-mets", HowMetViewSet, basename="howmet")
router.register(r"contacts", ContactViewSet, basename="contact")
router.register(r"phones", PhoneViewSet, basename="phone")

urlpatterns = router.urls