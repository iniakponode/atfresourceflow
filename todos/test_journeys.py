from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse


class SavedDataJourneyTests(TestCase):
    def post_form(self, client, url, data):
        token = client.cookies["csrftoken"].value
        return client.post(url, {**data, "csrfmiddlewaretoken": token}, secure=True)

    def test_registered_user_can_reopen_saved_data_in_a_new_session(self):
        first_session = Client(enforce_csrf_checks=True, headers={"Origin": "https://testserver"})
        next_session = Client(enforce_csrf_checks=True, headers={"Origin": "https://testserver"})
        username = "review-journey"
        password = "example-Journey!72-Mango"
        signup = reverse("sign_up")
        signin = reverse("sign_in")
        lists = reverse("todo_lists")

        self.assertContains(first_session.get(signup, secure=True), "Create an account")
        registered = self.post_form(first_session, signup, {
            "username": username, "password1": password, "password2": password,
        })
        self.assertRedirects(registered, lists, fetch_redirect_response=False)

        create_list = reverse("create_list")
        self.assertContains(first_session.get(create_list, secure=True), "List name")
        created = self.post_form(first_session, create_list, {"name": "Review checklist"})
        self.assertRedirects(created, lists, fetch_redirect_response=False)
        owner = get_user_model().objects.get(username=username)
        todo_list = owner.todo_lists.get(name="Review checklist")
        detail = reverse("list_detail", args=[todo_list.pk])

        self.assertContains(first_session.get(detail, secure=True), "Add item")
        added = self.post_form(first_session, detail, {"text": "Check the demo"})
        self.assertRedirects(added, detail, fetch_redirect_response=False)
        item = todo_list.items.get(text="Check the demo")
        status = reverse("update_item_status", args=[todo_list.pk, item.pk])
        completed = self.post_form(first_session, status, {"completed": "1"})
        self.assertRedirects(completed, detail, fetch_redirect_response=False)

        signed_out = self.post_form(first_session, reverse("sign_out"), {})
        self.assertRedirects(signed_out, signin, fetch_redirect_response=False)
        self.assertRedirects(
            first_session.get(lists, secure=True),
            f"{signin}?next={lists}",
            fetch_redirect_response=False,
        )

        self.assertContains(next_session.get(signin, secure=True), "Sign in")
        signed_in = self.post_form(next_session, signin, {"username": username, "password": password})
        self.assertRedirects(signed_in, lists, fetch_redirect_response=False)
        self.assertContains(next_session.get(lists, secure=True), "Review checklist")
        saved_list = next_session.get(detail, secure=True)
        self.assertContains(saved_list, "Check the demo")
        self.assertContains(saved_list, "Completed")
        self.assertContains(saved_list, "0 open items")
