from django.db import models

class ChallengeSettings(models.Model):
    secret_number = models.IntegerField(default=67)
    updated_by = models.CharField(max_length=100, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f'Текущее число: {self.secret_number}'
    
    @classmethod
    def get_secret(cls):
        obj, created = cls.objects.get_or_create(id=1)
        return obj.secret_number

class GuessAttempt(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    guessed_number = models.IntegerField()
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f'{self.user.username} - {self.guessed_number}'