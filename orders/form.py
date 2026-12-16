from django import forms
from django.contrib.auth.forms import AuthenticationForm

from orders.models import User


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    def clean_username(self) -> str:
        email = self.cleaned_data["username"]
        try:
            user = User.objects.get(email__iexact=email)
            print("User found:", user)
        except User.DoesNotExist:
            print("User not found")
            raise forms.ValidationError("Invalid email or password")
        except User.MultipleObjectsReturned:
            print("Multiple users found")
            raise forms.ValidationError("Invalid email or password")

        return user.username
