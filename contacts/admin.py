from django.contrib import admin
from .models import Category, City, HowMet, Contact, Phone


class PhoneInline(admin.TabularInline):
    model = Phone
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "created_at")
    search_fields = ("name",)
    list_filter = ("parent",)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(HowMet)
class HowMetAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("fullname", "website", "category", "role", "city", "behavior", "created_at")
    list_filter = ("behavior", "category", "role", "city", "how_met")
    search_fields = ("fullname", "website", "description")
    autocomplete_fields = ("category", "role", "city", "how_met")
    inlines = [PhoneInline]


@admin.register(Phone)
class PhoneAdmin(admin.ModelAdmin):
    list_display = ("phone", "category", "contact")
    search_fields = ("phone", "contact__fullname")
    list_filter = ("category",)