from rest_framework import serializers
from django.db import transaction

from .models import Category, City, HowMet, Contact, Phone


class CategorySerializer(serializers.ModelSerializer):
    """
    سریالایزر کامل دسته‌بندی/نقش.
    اگر parent خالی باشد یعنی «دسته‌بندی»، در غیر این صورت «نقش» است.
    """
    parent_name = serializers.CharField(source="parent.name", read_only=True)
    is_role = serializers.BooleanField(read_only=True)
    name = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = Category
        fields = ["id", "name", "parent", "parent_name", "is_role", "created_at"]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "parent": {"required": False, "allow_null": True},
        }

    def validate_parent(self, value):
        instance = getattr(self, "instance", None)
        if instance and value and value.pk == instance.pk:
            raise serializers.ValidationError("یک دسته‌بندی نمی‌تواند والد خودش باشد.")
        return value


class CategoryTreeSerializer(serializers.ModelSerializer):
    """نمایش درختی: هر دسته‌بندی ریشه به همراه نقش‌های (فرزندان) آن"""
    roles = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "roles"]

    def get_roles(self, obj):
        return CategorySerializer(obj.children.all(), many=True).data


class CitySerializer(serializers.ModelSerializer):
    name = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = City
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class HowMetSerializer(serializers.ModelSerializer):
    name = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = HowMet
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class PhoneSerializer(serializers.ModelSerializer):
    """برای nested write داخل ContactDetailSerializer"""
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Phone
        fields = ["id", "category", "phone"]
        extra_kwargs = {
            "category": {"required": False, "allow_blank": True, "allow_null": True},
            "phone": {"required": False, "allow_blank": True, "allow_null": True},
        }


class PhoneDetailSerializer(serializers.ModelSerializer):
    contact_fullname = serializers.CharField(source="contact.fullname", read_only=True)

    class Meta:
        model = Phone
        fields = ["id", "category", "phone", "contact", "contact_fullname"]
        extra_kwargs = {
            "category": {"required": False, "allow_blank": True, "allow_null": True},
            "phone": {"required": False, "allow_blank": True, "allow_null": True},
            "contact": {"required": False, "allow_null": True},
        }


class ContactListSerializer(serializers.ModelSerializer):
    """سریالایزر سبک برای لیست مخاطبین (شماره تلفن‌ها هم فقط برای نمایش برگردانده می‌شوند)"""
    category_name = serializers.CharField(source="category.name", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    city_name = serializers.CharField(source="city.name", read_only=True)
    how_met_name = serializers.CharField(source="how_met.name", read_only=True)
    behavior_display = serializers.CharField(source="get_behavior_display", read_only=True)
    phones = PhoneSerializer(many=True, read_only=True)

    class Meta:
        model = Contact
        fields = [
            "id",
            "fullname",
            "website",
            "city",
            "city_name",
            "name_city",
            "category",
            "category_name",
            "role",
            "role_name",
            "behavior",
            "behavior_display",
            "how_met_name",
            "phones",
            "address",
            "description",
            "created_at",
            "updated_at",
        ]


class ContactDetailSerializer(serializers.ModelSerializer):
    """سریالایزر کامل مخاطب با nested write شماره تلفن‌ها"""
    phones = PhoneSerializer(many=True, required=False)
    behavior_display = serializers.CharField(source="get_behavior_display", read_only=True)
    how_met_name = serializers.CharField(source="how_met.name", read_only=True)
    category_detail = CategorySerializer(source="category", read_only=True)
    role_detail = CategorySerializer(source="role", read_only=True)
    city_name = serializers.CharField(source="city.name", read_only=True)

    class Meta:
        model = Contact
        fields = [
            "id",
            "fullname",
            "website",
            "address",
            "city",
            "city_name",
            "name_city",
            "category",
            "category_detail",
            "role",
            "role_detail",
            "how_met",
            "how_met_name",
            "description",
            "behavior",
            "behavior_display",
            "phones",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
        extra_kwargs = {
            "fullname": {"required": False, "allow_blank": True, "allow_null": True},
            "website": {"required": False, "allow_blank": True, "allow_null": True},
            "address": {"required": False, "allow_blank": True, "allow_null": True},
            "city": {"required": False, "allow_null": True},
            "name_city": {"required": False, "allow_blank": True, "allow_null": True},
            "category": {"required": False, "allow_null": True},
            "role": {"required": False, "allow_null": True},
            "how_met": {"required": False, "allow_null": True},
            "description": {"required": False, "allow_blank": True, "allow_null": True},
            "behavior": {"required": False, "allow_blank": True, "allow_null": True},
        }

    def validate(self, attrs):
        # اگر category/role موجود نبود (مثلا در PATCH)، از نمونه‌ی فعلی بخوان
        category = attrs.get("category", getattr(self.instance, "category", None))
        role = attrs.get("role", getattr(self.instance, "role", None))

        if role and category and role.parent_id != category.id:
            raise serializers.ValidationError(
                {"role": "نقش انتخاب‌شده باید زیرمجموعه دسته‌بندی انتخابی باشد."}
            )
        if role and role.parent_id is None:
            raise serializers.ValidationError(
                {"role": "مقدار انتخاب‌شده برای نقش، خودش یک دسته‌بندی ریشه است."}
            )
        if category and category.parent_id is not None:
            raise serializers.ValidationError(
                {"category": "مقدار انتخاب‌شده برای دسته‌بندی نباید زیرمجموعه باشد."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        phones_data = validated_data.pop("phones", [])
        contact = Contact.objects.create(**validated_data)

        for phone_data in phones_data:
            phone_data.pop("id", None)
            Phone.objects.create(contact=contact, **phone_data)

        return contact

    @transaction.atomic
    def update(self, instance, validated_data):
        phones_data = validated_data.pop("phones", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if phones_data is not None:
            existing_ids = [p.id for p in instance.phones.all()]
            sent_ids = [p.get("id") for p in phones_data if p.get("id")]

            to_delete = set(existing_ids) - set(sent_ids)
            Phone.objects.filter(id__in=to_delete, contact=instance).delete()

            for phone_data in phones_data:
                phone_id = phone_data.pop("id", None)
                if phone_id and phone_id in existing_ids:
                    Phone.objects.filter(id=phone_id, contact=instance).update(**phone_data)
                else:
                    Phone.objects.create(contact=instance, **phone_data)

        return instance