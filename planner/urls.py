from planner.core.urls import urlpatterns as core_urls
from planner.goals.urls import urlpatterns as goals_urls
from planner.habits.urls import urlpatterns as habits_urls
from planner.planning.urls import urlpatterns as planning_urls
from planner.reviews.urls import urlpatterns as reviews_urls
from planner.sport.urls import urlpatterns as sport_urls
from planner.tasks.urls import urlpatterns as tasks_urls

app_name = "planner"

urlpatterns = [
    *core_urls,
    *tasks_urls,
    *planning_urls,
    *goals_urls,
    *habits_urls,
    *sport_urls,
    *reviews_urls,
]