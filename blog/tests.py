from django.test import TestCase
from django.contrib.auth.models import User
from .models import Post


class PostModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Jorik", password="Ac1234_567")
        self.post = Post.objects.create(title = "Django для профі", content = "Hi all", created_at = "", updated = "", author=)

    def test_string_representation(self):
        post = Post.objects.get(id=self.post.id)
        self.assertEqual(str(post), "Django для профі")

