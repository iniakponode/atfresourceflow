from django.test import SimpleTestCase

from .forms import TodoItemForm, TodoListForm


class TodoFormUnitTests(SimpleTestCase):
    form_fields = (
        (TodoListForm, "name", 120),
        (TodoItemForm, "text", 240),
    )

    def test_forms_trim_surrounding_whitespace(self):
        for form_class, field, _ in self.form_fields:
            with self.subTest(field=field):
                form = form_class({field: "  Weekly shopping  "})
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.cleaned_data[field], "Weekly shopping")

    def test_forms_require_nonblank_values(self):
        for form_class, field, _ in self.form_fields:
            for data in ({}, {field: "   "}):
                with self.subTest(field=field, data=data):
                    form = form_class(data)
                    self.assertFalse(form.is_valid())
                    self.assertEqual(form.errors.as_data()[field][0].code, "required")

    def test_forms_accept_the_limit_and_reject_one_character_over(self):
        for form_class, field, limit in self.form_fields:
            with self.subTest(field=field):
                at_limit = form_class({field: "a" * limit})
                too_long = form_class({field: "a" * (limit + 1)})
                self.assertTrue(at_limit.is_valid(), at_limit.errors)
                self.assertFalse(too_long.is_valid())
                self.assertEqual(too_long.errors.as_data()[field][0].code, "max_length")

    def test_list_form_only_accepts_a_name(self):
        form = TodoListForm({"name": "Household", "owner": 17})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data, {"name": "Household"})
        self.assertIsNone(form.save(commit=False).owner_id)

    def test_item_form_only_accepts_text_and_new_items_start_open(self):
        form = TodoItemForm({"text": "Buy rice", "todo_list": 17, "is_completed": "1"})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data, {"text": "Buy rice"})
        item = form.save(commit=False)
        self.assertIsNone(item.todo_list_id)
        self.assertFalse(item.is_completed)
