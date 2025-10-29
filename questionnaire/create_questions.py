# add in bash: export DJANGO_SETTINGS_MODULE=web_voice.settings
import sys
sys.path.append("/home/ubuntu/new_voice_experiment/")
import django
django.setup()

from questionnaire.question_list import QUESTIONNAIRE_QUESTIONS
from questionnaire.models import Question

def create_questions():
    for question_id, question_data in QUESTIONNAIRE_QUESTIONS.items():
        entry = Question(id=question_id, question=question_data["text"], type=question_data["type"])
        entry.save()
    print(f"Saved {question_id} questions")

if __name__ == "__main__":
    create_questions()    
