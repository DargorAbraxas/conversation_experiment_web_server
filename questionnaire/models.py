from datetime import datetime
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from pycountries import Country
from uuid import uuid4


class User(models.Model):
    def set_username():
        return datetime.now().strftime('%Y%m%d-%H%M%S-') + str(uuid4())

    def get_country_choices():
        return { country.value: country.name for country in Country }

    SEX_CHOICES = {
        "male": "Male",
        "female": "Female",
        "other": "Other"
    }

    EDUCATION_CHOICES = {
        "none": "No degree completed",
        "elementary": "Elementary School (basic education)",
        "high_school": "High School",
        "bachelor": "Bachelor's Degree",
        "master": "Master's Degree",
        "phd": "PhD or higher"
    }

    username = models.CharField(max_length=150, unique=True, default=set_username)
    age = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])

    country = models.CharField(max_length=2, choices=get_country_choices, default=None)
    sex = models.CharField(max_length=6, choices=SEX_CHOICES, default=None)
    education = models.CharField(choices=EDUCATION_CHOICES, default=None)

    def __str__(self):
        return f"User id: {self.id}"


class Question(models.Model):
    id = models.IntegerField(primary_key=True)
    question = models.TextField()
    type = models.CharField()

    def __str__(self):
        return f"Question id: {self.id}"


class Answer(models.Model):
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    question = models.ForeignKey(Question, on_delete=models.DO_NOTHING)
    answer = models.CharField()

    def __str__(self):
        return f"Answer to question: {self.question.question} by user: {self.user.username}"
