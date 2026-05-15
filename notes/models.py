from django.db import models
from django.conf import settings

def user_attachment_path(instance, filename):
    """Store files under media/attachments/<user_id>/<filename>"""
    return f'attachments/{instance.owner.id}/{filename}'

class Note(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Optional file attachment — stored in media/attachments/<user_id>/
    file_attachment = models.FileField(
        upload_to=user_attachment_path,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title
