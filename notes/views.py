from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Note
from .serializers import NoteSerializer
from users.permissions import IsOwner, IsEditorOrReadOnly

class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated, IsEditorOrReadOnly, IsOwner]

    def get_queryset(self):
        # Prevent IDOR by only returning notes owned by the current user
        return Note.objects.filter(owner=self.request.user)

    @transaction.atomic
    def perform_create(self, serializer):
        # Transaction atomicity ensures consistency during save
        serializer.save(owner=self.request.user)

    @transaction.atomic
    def perform_update(self, serializer):
        # Transaction atomicity ensures consistency during updates
        serializer.save()
