from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import TodoItem, TodoList


class ItemManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.owner = user_model.objects.create_user(username="List-owner")
        other_user = user_model.objects.create_user(username="Other-owner")
        cls.todo_list = TodoList.objects.create(owner=cls.owner, name="Shopping")
        cls.sibling_list = TodoList.objects.create(owner=cls.owner, name="Weekend")
        cls.private_list = TodoList.objects.create(owner=other_user, name="Private errands")
        cls.open_item = TodoItem.objects.create(todo_list=cls.todo_list, text="Buy milk")
        cls.completed_item = TodoItem.objects.create(
            todo_list=cls.todo_list, text="Buy bread", is_completed=True,
        )
        cls.sibling_item = TodoItem.objects.create(todo_list=cls.sibling_list, text="Wash the car")
        cls.private_item = TodoItem.objects.create(todo_list=cls.private_list, text="Private item")

    def setUp(self):
        self.client.force_login(self.owner)

    def test_list_detail_shows_its_items_and_the_index_counts_only_open_items(self):
        detail = reverse("list_detail", args=[self.todo_list.pk])
        index = self.client.get(reverse("todo_lists"))
        self.assertContains(index, f'href="{detail}"')
        self.assertEqual(
            dict(index.context["lists"].values_list("name", "open_item_count")),
            {"Shopping": 1, "Weekend": 1},
        )

        response = self.client.get(detail)
        self.assertEqual(list(response.context["items"]), [self.open_item, self.completed_item])
        self.assertContains(response, "1 open item")
        self.assertContains(response, "item-completed")
        self.assertContains(response, "Reopen")
        self.assertNotContains(response, self.sibling_item.text)
        self.assertNotContains(response, self.private_item.text)

    def test_add_creates_an_open_item_in_the_list_from_the_url(self):
        detail = reverse("list_detail", args=[self.todo_list.pk])
        response = self.client.post(detail, {
            "text": "  Buy tea  ", "todo_list": self.private_list.pk, "is_completed": "1",
        })
        self.assertRedirects(response, detail)
        item = TodoItem.objects.get(text="Buy tea")
        self.assertEqual(item.todo_list, self.todo_list)
        self.assertFalse(item.is_completed)
        self.assertContains(self.client.get(detail), "2 open items")

    def test_add_and_edit_validate_item_text(self):
        detail = reverse("list_detail", args=[self.todo_list.pk])
        edit = reverse("edit_item", args=[self.todo_list.pk, self.open_item.pk])
        for url in (detail, edit):
            for value, error in (("  ", "required"), ("a" * 241, "max_length")):
                with self.subTest(url=url, error=error):
                    response = self.client.post(url, {"text": value})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["form"].errors.as_data()["text"][0].code, error)
        self.open_item.refresh_from_db()
        self.assertEqual(self.open_item.text, "Buy milk")
        self.assertEqual(self.todo_list.items.count(), 2)

    def test_edit_preserves_the_items_list_and_completion_state(self):
        edit = reverse("edit_item", args=[self.todo_list.pk, self.completed_item.pk])
        self.assertContains(self.client.get(edit), 'value="Buy bread"')
        response = self.client.post(edit, {
            "text": "Buy sourdough", "todo_list": self.sibling_list.pk, "is_completed": "0",
        })
        self.assertRedirects(response, reverse("list_detail", args=[self.todo_list.pk]))
        self.completed_item.refresh_from_db()
        self.assertEqual(self.completed_item.text, "Buy sourdough")
        self.assertEqual(self.completed_item.todo_list, self.todo_list)
        self.assertTrue(self.completed_item.is_completed)

    def test_repeated_completion_requests_and_reopening_update_open_counts(self):
        detail = reverse("list_detail", args=[self.todo_list.pk])
        status_url = reverse("update_item_status", args=[self.todo_list.pk, self.open_item.pk])
        for completed, count in (("1", 0), ("1", 0), ("0", 1)):
            with self.subTest(completed=completed, count=count):
                self.assertRedirects(self.client.post(status_url, {"completed": completed}), detail)
                self.open_item.refresh_from_db()
                self.assertEqual(self.open_item.is_completed, completed == "1")
                self.assertEqual(self.client.get(detail).context["open_item_count"], count)
                index = self.client.get(reverse("todo_lists"))
                self.assertEqual(index.context["lists"].get(pk=self.todo_list.pk).open_item_count, count)

    def test_status_requires_post_csrf_and_a_valid_value(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        url = reverse("update_item_status", args=[self.todo_list.pk, self.open_item.pk])
        self.assertEqual(client.get(url).status_code, 405)
        self.assertEqual(client.post(url, {"completed": "1"}).status_code, 403)
        client.get(reverse("list_detail", args=[self.todo_list.pk]))
        response = client.post(url, {"completed": "unknown", "csrfmiddlewaretoken": client.cookies["csrftoken"].value})
        self.assertEqual(response.status_code, 400)
        self.open_item.refresh_from_db()
        self.assertFalse(self.open_item.is_completed)

    def test_delete_asks_for_confirmation_and_removes_only_the_item(self):
        detail = reverse("list_detail", args=[self.todo_list.pk])
        delete = reverse("delete_item", args=[self.todo_list.pk, self.open_item.pk])
        response = self.client.get(delete)
        self.assertContains(response, "Delete item?")
        self.assertContains(response, self.open_item.text)
        self.assertTrue(TodoItem.objects.filter(pk=self.open_item.pk).exists())

        self.assertRedirects(self.client.post(delete), detail)
        self.assertFalse(TodoItem.objects.filter(pk=self.open_item.pk).exists())
        self.assertEqual(self.todo_list.items.get(), self.completed_item)
        self.assertEqual(self.client.get(detail).context["open_item_count"], 0)

    def test_another_users_list_and_mismatched_item_urls_are_rejected(self):
        private_detail = reverse("list_detail", args=[self.private_list.pk])
        self.assertEqual(self.client.get(private_detail).status_code, 404)
        self.assertEqual(self.client.post(private_detail, {"text": "New item"}).status_code, 404)

        invalid_pairs = (
            (self.private_list.pk, self.private_item.pk),
            (self.todo_list.pk, self.private_item.pk),
            (self.todo_list.pk, self.sibling_item.pk),
        )
        for route in ("edit_item", "update_item_status", "delete_item"):
            for ids in invalid_pairs:
                with self.subTest(route=route, ids=ids):
                    url = reverse(route, args=ids)
                    self.assertEqual(self.client.post(url, {"text": "Changed", "completed": "1"}).status_code, 404)
        self.private_item.refresh_from_db()
        self.sibling_item.refresh_from_db()
        self.assertEqual(self.private_item.text, "Private item")
        self.assertEqual(self.sibling_item.text, "Wash the car")
        self.assertFalse(self.private_item.is_completed)
        self.assertFalse(self.sibling_item.is_completed)

    def test_signed_out_requests_for_item_pages_and_actions_redirect_to_sign_in(self):
        self.client.logout()
        detail = reverse("list_detail", args=[self.todo_list.pk])
        requests = [(detail, self.client.get), (detail, self.client.post)]
        for route in ("edit_item", "update_item_status", "delete_item"):
            requests.append((reverse(route, args=[self.todo_list.pk, self.open_item.pk]), self.client.post))
        for url, request in requests:
            with self.subTest(url=url, method=request.__name__):
                self.assertRedirects(
                    request(url),
                    f"{reverse('sign_in')}?next={url}",
                    fetch_redirect_response=False,
                )

    def test_deleting_a_list_removes_its_items(self):
        url = reverse("delete_list", args=[self.todo_list.pk])
        self.assertRedirects(self.client.post(url), reverse("todo_lists"))
        self.assertFalse(TodoItem.objects.filter(todo_list=self.todo_list).exists())
        self.assertTrue(TodoItem.objects.filter(pk=self.sibling_item.pk).exists())
