from django.contrib.auth.models import User
from django.db import models


def profile_avatar_path(instance: "Profile", filename: str) -> str:
    return "profiles/user_{pk}/avatars/{filename}".format(
        pk=instance.user.pk,
        filename=filename,
    )


class Profile(models.Model):
    user: User = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)
    avatar= models.ImageField(null=True, blank=True, upload_to=profile_avatar_path)

    def __str__(self):
        return f"Profile of {self.user.username}"
