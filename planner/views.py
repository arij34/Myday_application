from planner.core.views import dashboard, error_404, error_500, settings_page  # noqa: F401
from planner.core.backup import export_data, import_data  # noqa: F401
from planner.tasks.views import (  # noqa: F401
    task_create, task_delete, task_edit, task_list, task_status, task_toggle,
)
from planner.planning.views import (  # noqa: F401
    calendar_add_task, calendar_view, week, week_add_task, week_move_task,
)
from planner.goals.views import (  # noqa: F401
    goal_create, goal_delete, goal_edit, goals, milestone_add, milestone_toggle,
)
from planner.habits.views import (  # noqa: F401
    habit_complete, habit_create, habit_delete, habit_edit, habits,
)
from planner.reviews.views import journal, monthly_bilan, weekly_bilan  # noqa: F401  
from planner.sport.views import (  # noqa: F401
    exercise_add, exercise_create, exercise_delete, exercise_edit, exercise_library,
    exercise_library_delete, exercise_progress, session_complete, session_create,
    session_delete, session_detail, session_duplicate, session_edit, session_reorder,
    sport, sport_profile, weight_add, weight_delete, weight_edit,
)