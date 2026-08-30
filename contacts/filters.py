import django_filters as df
from .models import Contact, Category, City


class ContactFilter(df.FilterSet):
    fullname = df.CharFilter(field_name="fullname", lookup_expr="icontains")
    website = df.CharFilter(field_name="website", lookup_expr="icontains")
    behavior = df.ChoiceFilter(field_name="behavior", choices=Contact.Behavior.choices)
    how_met = df.NumberFilter(field_name="how_met_id")
    city = df.ModelChoiceFilter(field_name="city", queryset=City.objects.all())
    category = df.ModelChoiceFilter(
        field_name="category", queryset=Category.objects.filter(parent__isnull=True)
    )
    role = df.ModelChoiceFilter(
        field_name="role", queryset=Category.objects.filter(parent__isnull=False)
    )
    created_after = df.DateFilter(field_name="created_at", lookup_expr="gte")
    created_before = df.DateFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Contact
        fields = [
            "fullname",
            "website",
            "behavior",
            "how_met",
            "city",
            "category",
            "role",
            "created_after",
            "created_before",
        ]