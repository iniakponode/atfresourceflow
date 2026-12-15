from urllib.parse import urlencode

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse


class AccountFlowTests(TestCase):
    password = "sample-Password!87-willow"

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="Registered-user", password=cls.password
        )

    def test_signed_out_visitors_are_sent_to_sign_in(self):
        lists = reverse("todo_lists")
        protected_url = f"{lists}?view=all"
        response = self.client.get(protected_url, follow=True)

        self.assertEqual(response.redirect_chain, [
            (f"{reverse('sign_in')}?next=/lists/%3Fview%3Dall", 302)
        ])
        self.assertEqual(response.context["next"], protected_url)
        self.assertContains(response, "Sign in")
        self.assertNotContains(response, "Your lists")
        self.assertRedirects(self.client.get(reverse("home")), lists, fetch_redirect_response=False)

    def test_sign_up_hashes_password_and_creates_a_session(self):
        response = self.client.post(reverse("sign_up"), {
            "username": "new-user",
            "password1": self.password,
            "password2": self.password,
        })

        self.assertRedirects(response, reverse("todo_lists"))
        user = get_user_model().objects.get(username="new-user")
        self.assertTrue(user.check_password(self.password))
        self.assertNotEqual(user.password, self.password)
        self.assertContains(self.client.get(reverse("todo_lists")), "new-user")

    def test_sign_up_shows_missing_fields_and_duplicate_usernames(self):
        signup = reverse("sign_up")
        response = self.client.post(signup, {})
        for field in ("username", "password1", "password2"):
            self.assertEqual(response.context["form"].errors.as_data()[field][0].code, "required")

        response = self.client.post(signup, {
            "username": "REGISTERED-user",
            "password1": self.password,
            "password2": self.password,
        })
        self.assertContains(response, "already exists")
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_switching_account_forms_preserves_the_list_destination(self):
        destination = f"{reverse('todo_lists')}?view=all&sort=name"
        query = urlencode({"next": destination})
        signup = f"{reverse('sign_up')}?{query}"
        signin = f"{reverse('sign_in')}?{query}"

        response = self.client.get(destination, follow=True)
        self.assertContains(response, f'href="{signup}"')
        self.assertContains(self.client.get(signup), f'href="{signin}"')

        response = self.client.post(signup, {"next": destination})
        self.assertEqual(response.context["next"], destination)

        response = self.client.post(reverse("sign_up"), {
            "username": "new-user",
            "password1": self.password,
            "password2": self.password,
            "next": destination,
        })
        self.assertRedirects(response, destination)

    def test_sign_up_falls_back_to_lists_for_an_external_destination(self):
        signup = reverse("sign_up")
        destination = "https://example.com/"

        self.assertEqual(self.client.get(signup, {"next": destination}).context["next"], "")
        response = self.client.post(signup, {
            "username": "new-user",
            "password1": self.password,
            "password2": self.password,
            "next": destination,
        })
        self.assertRedirects(response, reverse("todo_lists"))

    def test_sign_in_shows_missing_fields_and_rejects_wrong_credentials(self):
        signin = reverse("sign_in")
        response = self.client.post(signin, {})
        for field in ("username", "password"):
            self.assertEqual(response.context["form"].errors.as_data()[field][0].code, "required")

        response = self.client.post(signin, {
            "username": self.user.username,
            "password": "incorrect",
        })
        self.assertContains(response, "Check your username and password. Both are case-sensitive.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_sign_in_rejects_case_changes_in_either_credential(self):
        signin = reverse("sign_in")
        attempts = {
            "username": (self.user.username.lower(), self.password),
            "password": (self.user.username, self.password.lower()),
        }

        for field, (username, password) in attempts.items():
            with self.subTest(field=field):
                response = self.client.post(signin, {"username": username, "password": password})

                self.assertContains(
                    response, "Check your username and password. Both are case-sensitive."
                )
                self.assertNotIn("_auth_user_id", self.client.session)

    def test_sign_in_returns_to_the_lists_page_and_survives_refresh(self):
        destination = f"{reverse('todo_lists')}?view=all"
        response = self.client.post(reverse("sign_in"), {
            "username": self.user.username,
            "password": self.password,
            "next": destination,
        })

        self.assertRedirects(response, destination)
        self.assertContains(self.client.get(destination), self.user.username)

    def test_expired_session_requires_sign_in_again(self):
        self.client.force_login(self.user)
        session = self.client.session
        session.set_expiry(-1)
        session.save()

        lists = reverse("todo_lists")
        self.assertRedirects(self.client.get(lists), f"{reverse('sign_in')}?next={lists}")

    def test_sign_out_requires_post_with_csrf_and_ends_the_session(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        lists = reverse("todo_lists")
        signin = reverse("sign_in")
        signout = reverse("sign_out")
        self.assertContains(client.get(lists), self.user.username)
        token = client.cookies["csrftoken"].value

        self.assertEqual(client.get(signout).status_code, 405)
        self.assertEqual(client.post(signout).status_code, 403)
        self.assertRedirects(client.post(signout, {"csrfmiddlewaretoken": token}), signin)
        self.assertRedirects(client.get(lists), f"{signin}?next={lists}")

    def test_stale_sign_in_form_after_sign_out_links_to_a_fresh_page(self):
        client = Client(enforce_csrf_checks=True, headers={"Origin": "https://testserver"})
        signin = reverse("sign_in")
        signout = reverse("sign_out")
        lists = reverse("todo_lists")
        home = reverse("home")
        credentials = {"username": self.user.username, "password": self.password}

        self.assertContains(client.get(signin, secure=True), "Sign in")
        old_token = client.cookies["csrftoken"].value
        first_sign_in = client.post(
            signin, {**credentials, "csrfmiddlewaretoken": old_token}, secure=True,
        )
        self.assertRedirects(first_sign_in, lists, fetch_redirect_response=False)

        current_token = client.cookies["csrftoken"].value
        self.assertNotEqual(old_token, current_token)
        signed_out = client.post(signout, {"csrfmiddlewaretoken": current_token}, secure=True)
        self.assertRedirects(signed_out, signin, fetch_redirect_response=False)

        rejected = client.post(
            signin, {**credentials, "csrfmiddlewaretoken": old_token}, secure=True,
        )
        self.assertTemplateUsed(rejected, "403_csrf.html")
        self.assertContains(rejected, f'href="{home}">Back to Resource Flow To-Do', status_code=403)
        self.assertNotIn("_auth_user_id", client.session)

        fresh_form = client.get(home, secure=True, follow=True)
        self.assertContains(fresh_form, "Sign in")
        fresh_token = client.cookies["csrftoken"].value
        signed_back_in = client.post(
            signin, {**credentials, "csrfmiddlewaretoken": fresh_token}, secure=True,
        )
        self.assertRedirects(signed_back_in, lists, fetch_redirect_response=False)
