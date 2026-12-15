from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Video, VideoLike


class VideoVoteTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="password")
        self.video = Video.objects.create(
            user=self.user,
            title="Test video",
            file_id="file-id",
            video_url="https://example.com/video.m3u8",
        )
        self.url = reverse("videos:vote", args=[self.video.id])

    def test_like_then_switch_to_dislike(self):
        self.client.force_login(self.user)

        response = self.client.post(self.url, {"vote": "like"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["likes"], 1)

        response = self.client.post(self.url, {"vote": "dislike"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["likes"], 0)
        self.assertEqual(data["dislikes"], 1)
        self.assertEqual(data["user_vote"], VideoLike.DISLIKE)

    def test_repeating_vote_removes_vote(self):
        self.client.force_login(self.user)

        self.client.post(self.url, {"vote": "like"})
        response = self.client.post(self.url, {"vote": "like"})

        data = response.json()
        self.assertEqual(data["likes"], 0)
        self.assertIsNone(data["user_vote"])
