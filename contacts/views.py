from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, City, HowMet, Contact, Phone
from .serializers import (
    CategorySerializer,
    CategoryTreeSerializer,
    CitySerializer,
    HowMetSerializer,
    ContactListSerializer,
    ContactDetailSerializer,
    PhoneDetailSerializer,
)
from .filters import ContactFilter


class CategoryViewSet(viewsets.ModelViewSet):
    """
    مدیریت دسته‌بندی‌ها و نقش‌ها (هر دو در همین مدل).
    برای فقط دسته‌بندی‌های ریشه: /categories/?parent__isnull=True (یا از /categories/roots/ استفاده کنید)
    """
    queryset = Category.objects.select_related("parent").all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]

    @action(detail=False, methods=["get"], url_path="tree")
    def tree(self, request):
        """GET /categories/tree/ -> دسته‌بندی‌های ریشه به همراه نقش‌های زیرمجموعه"""
        roots = self.get_queryset().filter(parent__isnull=True)
        return Response(CategoryTreeSerializer(roots, many=True).data)

    @action(detail=False, methods=["get"], url_path="roots")
    def roots(self, request):
        """GET /categories/roots/ -> فقط دسته‌بندی‌های سطح بالا (برای فیلد category)"""
        roots = self.get_queryset().filter(parent__isnull=True)
        return Response(CategorySerializer(roots, many=True).data)

    @action(detail=True, methods=["get"], url_path="roles")
    def roles(self, request, pk=None):
        """GET /categories/{id}/roles/ -> نقش‌های زیرمجموعه‌ی این دسته‌بندی (برای فیلد role)"""
        category = self.get_object()
        return Response(CategorySerializer(category.children.all(), many=True).data)


class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]


class HowMetViewSet(viewsets.ModelViewSet):
    queryset = HowMet.objects.all()
    serializer_class = HowMetSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]


class ContactViewSet(viewsets.ModelViewSet):
    queryset = (
        Contact.objects.select_related("how_met", "city", "category", "role")
        .prefetch_related("phones")
        .all()
    )
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = ContactFilter
    search_fields = ["fullname", "website", "description", "phones__phone"]
    ordering_fields = ["fullname", "created_at", "updated_at", "behavior"]

    def get_serializer_class(self):
        if self.action == "list":
            return ContactListSerializer
        return ContactDetailSerializer

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """GET /contacts/stats/ -> تعداد مخاطبین بر اساس رفتار"""
        data = {
            choice_value: self.get_queryset().filter(behavior=choice_value).count()
            for choice_value, _ in Contact.Behavior.choices
        }
        data["total"] = self.get_queryset().count()
        return Response(data)

    @action(detail=True, methods=["post"], url_path="add-phone")
    def add_phone(self, request, pk=None):
        """POST /contacts/{id}/add-phone/  body: {"category": "...", "phone": "..."}"""
        contact = self.get_object()
        serializer = PhoneDetailSerializer(data={**request.data, "contact": contact.id})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PhoneViewSet(viewsets.ModelViewSet):
    queryset = Phone.objects.select_related("contact").all()
    serializer_class = PhoneDetailSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["phone", "category", "contact__fullname"]
    ordering_fields = ["category"]