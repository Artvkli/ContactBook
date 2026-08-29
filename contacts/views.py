from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, HowMet, Contact, Phone
from .serializers import (
    CategorySerializer,
    CategoryTreeSerializer,
    HowMetSerializer,
    ContactListSerializer,
    ContactDetailSerializer,
    PhoneDetailSerializer,
)
from .filters import ContactFilter


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("parent").all()
    serializer_class = CategorySerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]

    @action(detail=False, methods=["get"], url_path="tree")
    def tree(self, request):
        """
        GET /categories/tree/  -> نمایش درختی دسته‌بندی‌های ریشه به همراه فرزندان
        """
        root_categories = self.get_queryset().filter(parent__isnull=True)
        serializer = CategoryTreeSerializer(root_categories, many=True)
        return Response(serializer.data)


class HowMetViewSet(viewsets.ModelViewSet):
    queryset = HowMet.objects.all()
    serializer_class = HowMetSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]


class ContactViewSet(viewsets.ModelViewSet):
    queryset = (
        Contact.objects.select_related("how_met")
        .prefetch_related("categories", "phones")
        .all()
    )
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = ContactFilter
    search_fields = ["fullname", "email", "description", "phones__phone"]
    ordering_fields = ["fullname", "created_at", "updated_at", "behavior"]

    def get_serializer_class(self):
        if self.action == "list":
            return ContactListSerializer
        return ContactDetailSerializer

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """
        GET /contacts/stats/  -> تعداد مخاطبین بر اساس رفتار (داغ/گرم/سرد/دیگر)
        """
        data = {
            choice_value: self.get_queryset().filter(behavior=choice_value).count()
            for choice_value, _ in Contact.Behavior.choices
        }
        data["total"] = self.get_queryset().count()
        return Response(data)

    @action(detail=True, methods=["post"], url_path="add-phone")
    def add_phone(self, request, pk=None):
        """
        POST /contacts/{id}/add-phone/  body: {"category": "...", "phone": "..."}
        """
        contact = self.get_object()
        serializer = PhoneDetailSerializer(
            data={**request.data, "contact": contact.id}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PhoneViewSet(viewsets.ModelViewSet):
    """
    مدیریت مستقل شماره تلفن‌ها (در کنار nested write از طریق ContactViewSet)
    """
    queryset = Phone.objects.select_related("contact").all()
    serializer_class = PhoneDetailSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["phone", "category", "contact__fullname"]
    ordering_fields = ["category"]
