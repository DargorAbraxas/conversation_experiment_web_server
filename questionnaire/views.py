from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from .forms import ParticipantForm, QuestionnaireForm, SpeakerForm
from .models import Answer, Question, User
from .response_generation.response_generation import set_speaker_topic

def index(request):
    return render(request, 'questionnaire/index.html')

def participant(request):
    if request.method == "POST":
        form = ParticipantForm(request.POST)
        if form.is_valid():
            if request.session.get("user_key"):
                user = User.objects.get(id=int(request.session["user_key"]))
            else:
                user = User()
            user.age = form.cleaned_data["age"]
            user.country = form.cleaned_data["country"]
            user.sex = form.cleaned_data["sex"]
            user.education = form.cleaned_data["education"]
            user.save()
            request.session["user_key"] = user.id
            return HttpResponseRedirect(reverse("questionnaire:options"))
    else:
        if request.session.get("user_key"):
            user = User.objects.get(id=request.session.get("user_key"))
            form = ParticipantForm(initial={
                "age": user.age,
                "sex": user.sex,
                "education": user.education,
                "country": user.country
            })
        else:
            form = ParticipantForm()
    
    context = {
        "form": form,
        "title": "Some info"
    }

    return render(request, "questionnaire/participant.html", context)


def options(request):
    user = User.objects.get(id=request.session["user_key"])
    preferred = user.answer_set.filter(question__id=1).first().answer if user.answer_set.filter(question__id=1).first() else None

    least = user.answer_set.filter(question__id=2).first().answer if user.answer_set.filter(question__id=2).first() else None
    neutral = user.answer_set.filter(question__id=3).first().answer if user.answer_set.filter(question__id=3).first() else None

    previous_answers = [preferred, least, neutral]
    form = SpeakerForm(previous_answers)

    title_option = "choose_preferred"
    if preferred and least:
        title_option = "choose_remaining"
    elif preferred:
        title_option = "choose_least"

    if request.method == "POST":
        form = SpeakerForm(previous_answers, request.POST)
        if form.is_valid():
            if not preferred:
                answer = Answer(user=user, question=Question.objects.get(id=1), answer=form.cleaned_data["speaker"])
                answer.save()
            elif not least:
                answer = Answer(user=user, question=Question.objects.get(id=2), answer=form.cleaned_data["speaker"])
                answer.save()
            elif not neutral:
                answer = Answer(user=user, question=Question.objects.get(id=3), answer=form.cleaned_data["speaker"])
                answer.save()
            context = {
                "speaker": form.cleaned_data["speaker"].capitalize()
            }
            return redirect("questionnaire:conversation_stream", speaker=answer.answer)
            
    if preferred and least and neutral:
        return HttpResponseRedirect(reverse("questionnaire:questionnaire"))
    
    context = {
        "form": form,
        "title": "Select speaker",
        "title_option": title_option
    }

    return render(request, "questionnaire/options.html", context)


def conversation_stream(request, speaker):
    speaker_name, topic = set_speaker_topic(speaker)
    context = {
        "speaker": speaker_name,
        "topic": topic
    }
    return render(request, "questionnaire/conversation_stream.html", context)


def questionnaire(request):
    if request.method == "POST":
        form = QuestionnaireForm(request.POST)
        return HttpResponseRedirect(reverse("questionnaire:place"))

    else:
        form = QuestionnaireForm()
        
    context = {
        "form": form,
        "title": "Questionnaire"
    }

    return render(request, "questionnaire/questionnaire.html", context)


def done(request):
    return render(request, "questionnaire/done.html")


def appendix(request):
    return render(request, "questionnaire/appendix.html")
