from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import TodoList


class ListManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.owner = user_model.objects.create_user(username="Owner")
        cls.other_user = user_model.objects.create_user(username="Another-user")
        cls.own_list = TodoList.objects.create(owner=cls.owner, name="Weekly shop")
        cls.other_list = TodoList.objects.create(owner=cls.other_user, name="Private plans")

    def setUp(self):
        self.client.force_login(self.owner)

    def test_list_page_shows_only_the_current_users_lists(self):
        response = self.client.get(reverse("todo_lists"))
        self.assertContains(response, self.own_list.name)
        self.assertNotContains(response, self.other_list.name)

    def test_creating_a_list_sets_its_owner_from_the_session(self):
        response = self.client.post(reverse("create_list"), {
            "name": "  Weekend jobs  ",
            "owner": self.other_user.pk,
        })
        self.assertRedirects(response, reverse("todo_lists"))
        self.assertTrue(TodoList.objects.filter(name="Weekend jobs", owner=self.owner).exists())
        self.assertContains(self.client.get(reverse("todo_lists")), "Weekend jobs")

    def test_create_and_rename_validate_names(self):
        urls = (reverse("create_list"), reverse("rename_list", args=[self.own_list.pk]))
        for url in urls:
            for name, error in (("   ", "required"), ("a" * 121, "max_length")):
                with self.subTest(url=url, error=error):
                    response = self.client.post(url, {"name": name})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["form"].errors.as_data()["name"][0].code, error)
        self.own_list.refresh_from_db()
        self.assertEqual(self.own_list.name, "Weekly shop")
        self.assertEqual(TodoList.objects.count(), 2)

    def test_renaming_a_list_preserves_its_owner(self):
        url = reverse("rename_list", args=[self.own_list.pk])
        self.assertContains(self.client.get(url), 'value="Weekly shop"')
        response = self.client.post(url, {"name": "Shopping", "owner": self.other_user.pk})
        self.assertRedirects(response, reverse("todo_lists"))
        self.own_list.refresh_from_db()
        self.assertEqual(self.own_list.name, "Shopping")
        self.assertEqual(self.own_list.owner, self.owner)

    def test_delete_displays_confirmation_and_requires_a_csrf_protected_post(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        url = reverse("delete_list", args=[self.own_list.pk])

        confirmation = client.get(url)
        self.assertContains(confirmation, "Delete list?")
        self.assertContains(confirmation, self.own_list.name)
        self.assertContains(confirmation, f'href="{reverse("todo_lists")}">Cancel')
        self.assertEqual(client.post(url).status_code, 403)
        self.assertTrue(TodoList.objects.filter(pk=self.own_list.pk).exists())

        token = client.cookies["csrftoken"].value
        response = client.post(url, {"csrfmiddlewaretoken": token})
        self.assertRedirects(response, reverse("todo_lists"))
        self.assertFalse(TodoList.objects.filter(pk=self.own_list.pk).exists())

    def test_direct_requests_for_another_users_list_return_not_found(self):
        for route in ("rename_list", "delete_list"):
            url = reverse(route, args=[self.other_list.pk])
            with self.subTest(route=route):
                self.assertEqual(self.client.get(url).status_code, 404)
                self.assertEqual(self.client.post(url, {"name": "Changed"}).status_code, 404)
        self.other_list.refresh_from_db()
        self.assertEqual(self.other_list.name, "Private plans")

    def test_signed_out_visitors_are_redirected_from_list_actions(self):
        self.client.logout()
        urls = (
            reverse("create_list"),
            reverse("rename_list", args=[self.own_list.pk]),
            reverse("delete_list", args=[self.own_list.pk]),
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertRedirects(
                    self.client.post(url, {"name": "Changed"}),
                    f"{reverse('sign_in')}?next={url}",
                    fetch_redirect_response=False,
                )
        self.own_list.refresh_from_db()
        self.assertEqual(self.own_list.name, "Weekly shop")
        self.assertEqual(TodoList.objects.count(), 2)
