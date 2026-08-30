from rest_framework import serializers
from django.db import transaction

from .models import Category, HowMet, Contact, Phone


class CategorySerializer(serializers.ModelSerializer):
    """
    سریالایزر کامل دسته‌بندی - برای ایجاد/ویرایش/نمایش تکی
    """
    parent_name = serializers.CharField(source="parent.name", read_only=True)

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "parent",
            "parent_name",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_parent(self, value):
        # جلوگیری از ست کردن خود دسته به عنوان والد خودش
        instance = getattr(self, "instance", None)
        if instance and value and value.pk == instance.pk:
            raise serializers.ValidationError("یک دسته‌بندی نمی‌تواند والد خودش باشد.")
        return value


class CategoryTreeSerializer(serializers.ModelSerializer):
    """
    نمایش درختی دسته‌بندی‌ها به همراه زیرمجموعه‌ها (فقط خواندنی)
    """
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "children"]

    def get_children(self, obj):
        qs = obj.children.all()
        return CategoryTreeSerializer(qs, many=True).data


class HowMetSerializer(serializers.ModelSerializer):
    class Meta:
        model = HowMet
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]


class PhoneSerializer(serializers.ModelSerializer):
    """
    سریالایزر شماره تلفن - برای استفاده تو در توی سریالایزر Contact
    و همچنین به صورت مستقل
    """
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Phone
        fields = ["id", "category", "phone"]


class PhoneDetailSerializer(serializers.ModelSerializer):
    """
    endpoint مستقل شماره تلفن که contact را هم نشان می‌دهد
    """
    contact_fullname = serializers.CharField(source="contact.fullname", read_only=True)

    class Meta:
        model = Phone
        fields = ["id", "category", "phone", "contact", "contact_fullname"]


class ContactListSerializer(serializers.ModelSerializer):
    """
    سریالایزر لیست مخاطبین با اطلاعات کامل مورد نیاز
    """

    how_met_name = serializers.CharField(
        source="how_met.name",
        read_only=True
    )

    categories_detail = CategorySerializer(source="categories", many=True, read_only=True)

    behavior_display = serializers.CharField(
        source="get_behavior_display",
        read_only=True
    )

    phones_count = serializers.IntegerField(
        source="phones.count",
        read_only=True
    )

    phones = PhoneSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Contact
        fields = [
            "id",
            "fullname",
            "email",
            "address",
            "description",
            "behavior",
            "behavior_display",
            "how_met_name",
            "categories_detail",
            "phones_count",
            "phones",
            "created_at",
            "updated_at",
        ]

    def get_categories_names(self, obj):
        return [c.name for c in obj.categories.all()]


class ContactDetailSerializer(serializers.ModelSerializer):
    """
    سریالایزر کامل مخاطب - شامل ایجاد/ویرایش تو در توی شماره تلفن‌ها
    """
    phones = PhoneSerializer(many=True, required=False)
    behavior_display = serializers.CharField(source="get_behavior_display", read_only=True)
    how_met_name = serializers.CharField(source="how_met.name", read_only=True)
    categories_detail = CategorySerializer(source="categories", many=True, read_only=True)

    class Meta:
        model = Contact
        fields = [
            "id",
            "fullname",
            "email",
            "address",
            "categories",
            "categories_detail",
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

    @transaction.atomic
    def create(self, validated_data):
        phones_data = validated_data.pop("phones", [])
        categories = validated_data.pop("categories", [])

        contact = Contact.objects.create(**validated_data)
        if categories:
            contact.categories.set(categories)

        for phone_data in phones_data:
            phone_data.pop("id", None)
            Phone.objects.create(contact=contact, **phone_data)

        return contact

    @transaction.atomic
    def update(self, instance, validated_data):
        phones_data = validated_data.pop("phones", None)
        categories = validated_data.pop("categories", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if categories is not None:
            instance.categories.set(categories)

        if phones_data is not None:
            existing_ids = [p.id for p in instance.phones.all()]
            sent_ids = [p.get("id") for p in phones_data if p.get("id")]

            # حذف شماره‌هایی که دیگر ارسال نشده‌اند
            to_delete = set(existing_ids) - set(sent_ids)
            Phone.objects.filter(id__in=to_delete, contact=instance).delete()

            # ایجاد یا به‌روزرسانی شماره‌ها
            for phone_data in phones_data:
                phone_id = phone_data.pop("id", None)
                if phone_id and phone_id in existing_ids:
                    Phone.objects.filter(id=phone_id, contact=instance).update(**phone_data)
                else:
                    Phone.objects.create(contact=instance, **phone_data)

        return instance
