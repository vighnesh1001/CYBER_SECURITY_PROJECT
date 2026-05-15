from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Note
import json

User = get_user_model()

class NoteTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='StrongPassword123!')
        self.user2 = User.objects.create_user(username='user2', password='StrongPassword123!')
        
        self.note1 = Note.objects.create(title='Note 1', content='Content 1', owner=self.user1)
        
        self.notes_url = reverse('note-list')
        self.note1_url = reverse('note-detail', kwargs={'pk': self.note1.pk})
        self.csrf_url = reverse('auth_csrf')

    def test_xss_prevention(self):
        """Test that malicious scripts are stripped from notes before saving."""
        self.client.force_authenticate(user=self.user1)
        
        malicious_content = "<script>alert('XSS')</script><b>Safe</b>"
        data = {
            'title': 'Test XSS',
            'content': malicious_content
        }
        
        response = self.client.post(self.notes_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Bleach replaces <script> with &lt;script&gt; by default if it escapes it,
        # or completely strips it depending on config. We check that `<script>` isn't literal.
        self.assertNotIn('<script>', response.data['content'])
        self.assertIn('&lt;script&gt;', response.data['content']) # Bleach escapes it

    def test_idor_prevention(self):
        """Test that user2 cannot access user1's note (IDOR)."""
        # Authenticate as user2
        self.client.force_authenticate(user=self.user2)
        
        # Try to retrieve user1's note
        response = self.client.get(self.note1_url)
        # Should be 404 because get_queryset filters by owner
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        # Try to update user1's note
        response = self.client.put(self.note1_url, {'title': 'Hacked', 'content': 'Hacked'})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        # Verify the note is unchanged
        self.note1.refresh_from_db()
        self.assertEqual(self.note1.title, 'Note 1')

    def test_csrf_endpoint(self):
        """Test that the CSRF token endpoint returns a token."""
        response = self.client.get(self.csrf_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('csrfToken', response.data)
        self.assertIsNotNone(response.data['csrfToken'])
