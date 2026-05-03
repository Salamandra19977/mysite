from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["name", "age", "score", "hours_studied"]

    def clean_score(self):
        score = self.cleaned_data.get("score")
        if score < 0 or score > 100:
            raise forms.ValidationError("Score incorrect")
        return score

    def clean_age(self):
        age = self.cleaned_data.get("age")
        if age < 1 or age > 120:
            raise forms.ValidationError("Age incorrect")
        return age
