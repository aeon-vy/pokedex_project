from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_signup_creates_user_and_redirects_to_login(self):
        resp = self.client.post(reverse('signup'), {
            'username': 'newuser', 'password1': 'sturdy-pass-9182', 'password2': 'sturdy-pass-9182',
        })
        self.assertRedirects(resp, reverse('login'))
        self.assertTrue(get_user_model().objects.filter(username='newuser').exists())

    def test_login_then_logout(self):
        get_user_model().objects.create_user('u', password='sturdy-pass-9182')
        resp = self.client.post(reverse('login'), {'username': 'u', 'password': 'sturdy-pass-9182'})
        self.assertRedirects(resp, reverse('team_list'))
        resp = self.client.post(reverse('logout'))
        self.assertRedirects(resp, reverse('pokemon_list'))

    def test_pages_render(self):
        for name in ('login', 'signup', 'pokemon_list'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
