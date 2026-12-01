from django import forms

from planner.core.forms import DateInput

from .models import DailyJournal, MonthlyBilan, WeeklyBilan


class JournalForm(forms.ModelForm):
    class Meta:
        model = DailyJournal
        exclude = ["date"]
        labels = {
            "activities": "Qu'ai-je fait aujourd'hui ?",
            "achievements": "Mes réussites",
            "gratitude": "De quoi suis-je reconnaissante ?",
            "difficulties": "Difficultés rencontrées",
            "tomorrow": "Que puis-je améliorer demain ?",
            "mood": "Mon humeur",
        }


class WeeklyBilanForm(forms.ModelForm):
    class Meta:
        model = WeeklyBilan
        exclude = ["week_start", "updated_at"]
        widgets = {
            "review_date": DateInput(),
            "rating": forms.NumberInput(attrs={"min": 0, "max": 10}),
            "summary_word": forms.TextInput(attrs={"placeholder": "Ex. : Productive"}),
            **{
                name: forms.Textarea(attrs={"rows": 3})
                for name in (
                    "achievements", "proud_of", "habit_kept", "goals_achieved", "goals_missed",
                    "tasks_to_postpone", "obstacles", "time_wasted", "to_improve", "gratitude",
                    "lessons", "change_next_week",
                )
            },
        }
        labels = {
            "review_date": "Date du bilan",
            "mood": "Humeur générale",
            "achievements": "Quelles sont les choses que j'ai accomplies cette semaine ?",
            "proud_of": "De quoi suis-je fière ?",
            "habit_kept": "Quelle bonne habitude ai-je réussi à maintenir ?",
            "goals_achieved": "Quels objectifs ai-je atteints ?",
            "goals_missed": "Quels objectifs n'ai-je pas atteints ?",
            "tasks_to_postpone": "Quelles tâches restent à reporter ?",
            "obstacles": "Qu'est-ce qui m'a empêchée d'avancer ?",
            "time_wasted": "Qu'est-ce qui m'a fait perdre du temps ?",
            "to_improve": "Qu'est-ce que je dois améliorer ?",
            "gratitude": "Quelles sont les 3 choses pour lesquelles je suis reconnaissante cette semaine ?",
            "lessons": "Qu'ai-je appris cette semaine ?",
            "change_next_week": "Qu'est-ce que je souhaite changer la semaine prochaine ?",
            "rating": "Note de ma semaine (/10)",
            "summary_word": "Mon mot pour résumer cette semaine",
        }


class MonthlyBilanForm(forms.ModelForm):
    class Meta:
        model = MonthlyBilan
        exclude = ["month_start", "updated_at"]
        widgets = {
            "review_date": DateInput(),
            "rating": forms.NumberInput(attrs={"min": 0, "max": 10}),
            "summary_word": forms.TextInput(attrs={"placeholder": "Ex. : Évolution"}),
            **{
                name: forms.Textarea(attrs={"rows": 3})
                for name in (
                    "achievements_personal", "achievements_academic", "achievements_sport",
                    "achievements_spiritual", "proud_of", "goals_achieved", "goals_missed",
                    "goals_why", "difficulties", "obstacles", "to_improve", "gratitude",
                    "learned_about_self", "life_changes", "habits_developed", "start_state",
                    "current_state", "progress_proud", "next_priorities", "next_goals",
                    "next_changes", "message_future_self",
                )
            },
        }
        labels = {
            "review_date": "Date du bilan",
            "mood": "Humeur générale",
            "achievements_personal": "Mes réussites personnelles",
            "achievements_academic": "Mes réussites académiques et professionnelles",
            "achievements_sport": "Mes réussites sportives et santé",
            "achievements_spiritual": "Mes réussites spirituelles",
            "proud_of": "De quoi suis-je fière ?",
            "goals_achieved": "Quels objectifs ai-je atteints ?",
            "goals_missed": "Quels objectifs n'ai-je pas atteints ?",
            "goals_why": "Pourquoi ?",
            "difficulties": "Les difficultés rencontrées",
            "obstacles": "Les obstacles",
            "to_improve": "Ce que je dois améliorer",
            "gratitude": "Les 3 choses pour lesquelles je suis reconnaissante",
            "learned_about_self": "Qu'ai-je appris sur moi-même ?",
            "life_changes": "Qu'est-ce qui a changé dans ma vie ?",
            "habits_developed": "Quelles habitudes ai-je développées ?",
            "start_state": "Comment étais-je au début du mois ?",
            "current_state": "Comment suis-je aujourd'hui ?",
            "progress_proud": "Quelle progression me rend fière ?",
            "next_priorities": "Mes priorités",
            "next_goals": "Mes objectifs principaux",
            "next_changes": "Ce que je souhaite changer",
            "rating": "Note du mois (/10)",
            "summary_word": "Mon mot pour résumer le mois",
            "message_future_self": "Un message à mon futur moi",
        }