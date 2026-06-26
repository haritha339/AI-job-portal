from django.db import models
from django.contrib.auth.models import User


# Profile holds additional user info linked to Django's built-in User
class Profile(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE)
	full_name = models.CharField(max_length=200, blank=True)
	age = models.PositiveIntegerField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return self.user.username
