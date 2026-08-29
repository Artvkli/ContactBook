import django_filters as df
from .models import Contact, Category


class ContactFilter(df.FilterSet):
    fullname = df.CharFilter(field_name="fullname", lookup_expr="icontains")
    email = df.CharFilter(field_name="email", lookup_expr="icontains")
    behavior = df.ChoiceFilter(field_name="behavior", choices=Contact.Behavior.choices)
    how_met = df.NumberFilter(field_name="how_met_id")
    category = df.ModelChoiceFilter(field_name="categories", queryset=Category.objects.all())
    created_after = df.DateFilter(field_name="created_at", lookup_expr="gte")
    created_before = df.DateFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Contact
        fields = [
            "fullname",
            "email",
            "behavior",
            "how_met",
            "category",
            "created_after",
            "created_before",
        ]
