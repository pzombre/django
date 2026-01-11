from django.db import models
from django.test import TestCase


class TOAuthor(models.Model):
    name = models.CharField(max_length=100)
    rank = models.IntegerField(unique=True, null=True)

    class Meta:
        ordering = ["name"]


class TOReference(models.Model):
    code = models.CharField(max_length=10, unique=True)


class TOEditor(models.Model):
    name = models.CharField(max_length=100)


class TOBook(models.Model):
    title = models.CharField(max_length=100)
    author = models.ForeignKey(TOAuthor, on_delete=models.CASCADE, null=True)
    publication_date = models.DateField()
    isbn = models.CharField(max_length=13, unique=True)
    publisher = models.ForeignKey(TOReference, on_delete=models.CASCADE, null=False)
    editor = models.OneToOneField(TOEditor, on_delete=models.CASCADE, null=False)

    class Meta:
        unique_together = [["title", "publisher"]]
        constraints = [
            models.UniqueConstraint(
                fields=["publication_date", "publisher"], name="unique_pub_publisher"
            )
        ]


class TotallyOrderedTests(TestCase):
    def test_basic_ordering(self):
        self.assertIs(TOAuthor.objects.all().totally_ordered, False)
        self.assertIs(TOAuthor.objects.order_by("pk").totally_ordered, True)
        self.assertIs(TOBook.objects.order_by("isbn").totally_ordered, True)

    def test_composite_constraints(self):
        self.assertIs(
            TOBook.objects.order_by("title", "publisher_id").totally_ordered, True
        )
        self.assertIs(
            TOBook.objects.order_by("title", "publisher").totally_ordered, False
        )
        self.assertIs(TOBook.objects.order_by("title").totally_ordered, False)
        self.assertIs(
            TOBook.objects.order_by("publication_date", "publisher_id").totally_ordered,
            True,
        )

    def test_reverse_ordering(self):
        self.assertIs(TOAuthor.objects.order_by("-pk").totally_ordered, True)
        self.assertIs(TOBook.objects.order_by("-isbn").totally_ordered, True)

    def test_f_expressions(self):
        self.assertIs(TOAuthor.objects.order_by(models.F("pk")).totally_ordered, True)
        self.assertIs(
            TOAuthor.objects.order_by(models.F("name")).totally_ordered, False
        )

    def test_nullable_unique_field(self):
        self.assertIs(TOAuthor.objects.order_by("rank").totally_ordered, False)
        self.assertIs(TOAuthor.objects.order_by("rank", "pk").totally_ordered, True)

    def test_one_to_one_relation(self):
        self.assertIs(TOBook.objects.order_by("editor").totally_ordered, False)
        self.assertIs(TOBook.objects.order_by("editor_id").totally_ordered, True)

    def test_relation_traversal(self):
        self.assertIs(TOBook.objects.order_by("publisher__code").totally_ordered, False)
