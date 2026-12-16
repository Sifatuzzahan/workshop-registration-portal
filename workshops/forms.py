import re

from django import forms
from django.core.exceptions import ValidationError

from .models import Registration, Workshop

REFERENCE_PATTERN = re.compile(r"^REG-[0-9A-F]{8}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9][0-9\s\-()]{5,18}$")


class OpenWorkshopChoiceField(forms.ModelChoiceField):
    """Lists only open workshops, but explains clearly if a closed one is submitted."""

    def to_python(self, value):
        try:
            return super().to_python(value)
        except ValidationError:
            raw = str(value).strip()
            if raw.isascii() and raw.isdigit() and len(raw) < 10:
                closed = Workshop.objects.filter(pk=int(raw), registration_open=False).first()
                if closed:
                    raise ValidationError(
                        "Registration for “%(title)s” is closed. "
                        "Please choose a workshop that is open.",
                        code="closed",
                        params={"title": closed.title},
                    )
            raise


class RegistrationForm(forms.ModelForm):
    workshop = OpenWorkshopChoiceField(
        queryset=Workshop.objects.none(),
        empty_label="Choose a workshop",
        error_messages={
            "required": "Please choose a workshop.",
            "invalid_choice": "That workshop is not available. Please choose one from the list.",
        },
    )

    class Meta:
        model = Registration
        fields = ["full_name", "email", "phone", "workshop", "message"]
        labels = {"full_name": "Full name", "email": "Email address", "phone": "Phone number"}
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "e.g. Ayesha Rahman", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "+8801XXXXXXXXX", "autocomplete": "tel"}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Anything you would like us to know (optional)"}),
        }
        error_messages = {
            "full_name": {"required": "Please enter your full name."},
            "email": {
                "required": "Please enter your email address.",
                "invalid": "Please enter a valid email address, like name@example.com.",
            },
            "phone": {"required": "Please enter your phone number."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Evaluated on every form instance, so a workshop closed a minute ago disappears.
        self.fields["workshop"].queryset = Workshop.objects.filter(registration_open=True)

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not PHONE_PATTERN.match(phone):
            raise ValidationError("Please enter a valid phone number (digits, spaces, + - ( ) only).")
        return phone

    def clean_full_name(self):
        return " ".join(self.cleaned_data["full_name"].split())

    def clean(self):
        cleaned = super().clean()
        workshop = cleaned.get("workshop")
        # Final availability check at the moment of processing.
        if workshop and not Workshop.objects.filter(pk=workshop.pk, registration_open=True).exists():
            self.add_error("workshop", "Registration for this workshop has just closed.")
        return cleaned


class StatusLookupForm(forms.Form):
    reference = forms.CharField(
        label="Registration ID",
        error_messages={"required": "Please enter your registration ID."},
        widget=forms.TextInput(attrs={"placeholder": "REG-A7C9D2F1", "autocomplete": "off"}),
    )

    def clean_reference(self):
        value = self.cleaned_data["reference"].strip().upper()
        if not REFERENCE_PATTERN.match(value):
            raise ValidationError(
                "That doesn’t look like a registration ID. "
                "It should be “REG-” followed by 8 letters or digits (A–F, 0–9), e.g. REG-A7C9D2F1."
            )
        return value
