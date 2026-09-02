from django.core.exceptions import ValidationError
from django.db import models


class Category(models.Model):
    """
    دسته‌بندی سلسله‌مراتبی.
    گره‌های ریشه (parent=None) به عنوان «دسته‌بندی» و گره‌های فرزند
    به عنوان «نقش» زیرمجموعه‌ی همان دسته‌بندی استفاده می‌شوند.
    مثال: پیمانکار (دسته‌بندی) -> نجار / بنا (نقش‌ها)
    """
    name = models.CharField(
        max_length=100, blank=True, null=True, default="",
        verbose_name="نام",
    )
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True,
        related_name="children", verbose_name="دسته‌بندی والد",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
        ordering = ["name"]

    def __str__(self):
        return f"{self.parent} → {self.name}" if self.parent else (self.name or "")

    @property
    def is_role(self):
        """آیا این گره یک نقش (زیرمجموعه‌ی یک دسته‌بندی) است؟"""
        return self.parent_id is not None


class City(models.Model):
    name = models.CharField(
        max_length=100, blank=True, null=True, default="",
        verbose_name="شهر",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "شهر"
        verbose_name_plural = "شهرها"
        ordering = ["name"]

    def __str__(self):
        return self.name or ""


class HowMet(models.Model):
    name = models.CharField(
        max_length=100, blank=True, null=True, default="",
        verbose_name="نحوه آشنایی",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "نحوه آشنایی"
        verbose_name_plural = "نحوه‌های آشنایی"
        ordering = ["name"]

    def __str__(self):
        return self.name or ""


class Contact(models.Model):
    class Behavior(models.TextChoices):
        HOT = "hot", "داغ"
        WARM = "warm", "گرم"
        COLD = "cold", "سرد"
        OTHER = "other", "دیگر"

    fullname = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        default="",
        verbose_name="نام و نام خانوادگی",
    )

    website = models.URLField(
        blank=True,
        null=True,
        verbose_name="آدرس اینترنتی",
    )

    address = models.TextField(
        blank=True,
        null=True,
        default="",
        verbose_name="آدرس",
    )

    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts",
        verbose_name="شهر",
    )

    name_city = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        default="",
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts_as_category",
        verbose_name="دسته‌بندی",
        limit_choices_to={"parent__isnull": True},
    )

    role = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts_as_role",
        verbose_name="نقش",
        limit_choices_to={"parent__isnull": False},
    )

    how_met = models.ForeignKey(
        HowMet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts",
        verbose_name="نحوه آشنایی",
    )

    description = models.TextField(
        blank=True,
        null=True,
        default="",
        verbose_name="توضیحات",
    )

    behavior = models.CharField(
        max_length=30,
        choices=Behavior.choices,
        default=Behavior.OTHER,
        blank=True,
        null=True,
        verbose_name="رفتار",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "مخاطب"
        verbose_name_plural = "مخاطبین"
        ordering = ["-created_at"]

    def __str__(self):
        return self.fullname or ""

    def clean(self):

        if self.role_id and self.category_id:
            if self.role.parent_id != self.category_id:
                raise ValidationError(
                    {"role": "نقش انتخاب‌شده باید زیرمجموعه دسته‌بندی انتخابی باشد."}
                )
        if self.role_id and not self.role.is_role:
            raise ValidationError({"role": "مقدار انتخاب‌شده برای نقش، خودش یک دسته‌بندی ریشه است."})
        if self.category_id and self.category.is_role:
            raise ValidationError({"category": "مقدار انتخاب‌شده برای دسته‌بندی نباید زیرمجموعه باشد."})


class Phone(models.Model):
    category = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        default="",
        verbose_name="نوع شماره",
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        default="",
        verbose_name="شماره تلفن",
    )

    contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="phones",
        verbose_name="مخاطب",
    )

    class Meta:
        verbose_name = "شماره تلفن"
        verbose_name_plural = "شماره‌های تلفن"
        ordering = ["category"]

    def __str__(self):
        return self.phone or ""