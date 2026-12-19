import re
from django import forms
from .models import Registration, Workshop

REGISTRATION_ID_REGEX = re.compile(r"^REG-[0-9A-F]{8}$")


class RegistrationForm(forms.ModelForm):
    workshop = forms.ModelChoiceField(
        queryset=Workshop.objects.filter(registration_open=True),
        empty_label="-- Select an Open Workshop --",
        widget=forms.Select(attrs={"class": "form-control"}),
    )

    class Meta:
        model = Registration
        fields = ["full_name", "email", "phone", "workshop", "message"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Alice Johnson"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control", "placeholder": "e.g., alice@example.com"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., +1-555-0142"}
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Optional notes, background, or questions...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["workshop"].queryset = Workshop.objects.filter(registration_open=True)
        self.fields["message"].required = False

    def clean_full_name(self):
        name = (self.cleaned_data.get("full_name") or "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name (at least 2 characters).")
        return name

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        digits = re.sub(r"\D", "", phone)
        if len(digits) < 6:
            raise forms.ValidationError("Please enter a valid phone number (at least 6 digits).")
        return phone

    def clean(self):
        cleaned_data = super().clean()
        raw_workshop_id = self.data.get(self.add_prefix("workshop")) if self.is_bound else None

        if "workshop" in self.errors and raw_workshop_id:
            try:
                selected = Workshop.objects.filter(pk=int(raw_workshop_id)).first()
            except (TypeError, ValueError):
                selected = None

            if selected and not selected.registration_open:
                self.errors["workshop"] = self.error_class(
                    [
                        f"Registration for '{selected.title}' ({selected.workshop_code}) is currently closed. Please choose an open workshop."
                    ]
                )

        workshop = cleaned_data.get("workshop")
        if workshop and not workshop.registration_open:
            self.add_error(
                "workshop",
                f"Registration for '{workshop.title}' ({workshop.workshop_code}) is currently closed.",
            )

        return cleaned_data


class StatusLookupForm(forms.Form):
    registration_id = forms.CharField(
        required=False,
        max_length=32,
        label="Registration ID",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "e.g., REG-A7C9D2F1",
                "autocomplete": "off",
            }
        ),
    )

    def clean_registration_id(self):
        raw_val = (self.cleaned_data.get("registration_id") or "").strip().upper()
        if not raw_val:
            raise forms.ValidationError("Please enter a registration ID to check status.")
        if not REGISTRATION_ID_REGEX.match(raw_val):
            raise forms.ValidationError(
                "Invalid registration ID format. Expected format: REG-XXXXXXXX (8 hexadecimal characters)."
            )
        return raw_val
