from rest_framework.test import APITestCase
from django.urls import reverse
from rest_framework import status
from django.contrib.auth import get_user_model
from django.conf import settings

User = get_user_model()

class AuthTests(APITestCase):
    def setUp(self):
        self.register_url = reverse('auth_register')
        self.login_url = reverse('auth_login')
        self.me_url = reverse('auth_me')
        self.logout_url = reverse('auth_logout')
        
        self.user_data = {
            'username': 'testuser',
            'password': 'StrongPassword123!',
            'email': 'testuser@example.com'
        }

    def test_register_user(self):
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.get().username, 'testuser')

    def test_login_user_sets_cookies(self):
        self.client.post(self.register_url, self.user_data)
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'StrongPassword123!'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify HttpOnly cookies are set
        auth_cookie = response.cookies.get(settings.SIMPLE_JWT['AUTH_COOKIE'])
        self.assertIsNotNone(auth_cookie)
        self.assertTrue(auth_cookie['httponly'])
        self.assertEqual(auth_cookie['samesite'], 'Lax')

    def test_access_me_endpoint_with_cookie(self):
        self.client.post(self.register_url, self.user_data)
        # Login
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'StrongPassword123!'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Request Me
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['role'], 'VIEWER')

    def test_logout_clears_cookies(self):
        self.client.post(self.register_url, self.user_data)
        self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'StrongPassword123!'
        })
        
        response = self.client.post(self.logout_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify cookie is cleared (max-age=0 or empty value)
        auth_cookie = response.cookies.get(settings.SIMPLE_JWT['AUTH_COOKIE'])
        self.assertTrue(auth_cookie.value == '' or auth_cookie['max-age'] == 0)

    def test_weak_password_rejected(self):
        weak_data = self.user_data.copy()
        weak_data['password'] = 'weak'
        response = self.client.post(self.register_url, weak_data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data)
