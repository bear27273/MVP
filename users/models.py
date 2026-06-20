from django.db import models
from django.contrib.auth.models import User
from PIL import Image

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(default='avatars/default.jpg', upload_to='avatars/')
    age = models.IntegerField(null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True, default='')
    interests = models.CharField(max_length=200, blank=True, default='')
    is_verified = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    karma = models.IntegerField(default=0)
    premium_badge = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    friends = models.ManyToManyField('self', blank=True, symmetrical=True)
    
    def __str__(self):
        return f'{self.user.username}'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.avatar:
            try:
                img = Image.open(self.avatar.path)
                if img.height > 300 or img.width > 300:
                    img.thumbnail((300, 300))
                    img.save(self.avatar.path)
            except:
                pass

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()