# 21-Day Life Upgrade Planner

A fully functional self-improvement web application inspired by the "21 Days" self-improvement concept. The application helps users build habits, adjust lifestyle factors, and complete daily reflections based on their chosen growth domain.

## Technology Stack

* **Backend**: Python Flask
* **Database**: SQLite (built-in storage file at `database/database.db`)
* **Frontend**: Pure HTML5 and CSS3 (**Strictly NO JavaScript**)
* **Theme**: Responsive dark/light theme driven entirely by CSS and Flask sessions

---

## File Structure

```text
/workspace
├── app.py                    # Main Flask application, DB triggers, 21-day dataset templates, API routes
├── database/
│   └── database.db           # SQLite database file (created automatically on startup)
├── static/
│   └── style.css             # Main stylesheet containing design variables, layouts, and animations
├── templates/
│   ├── index.html            # Landing / welcome page
│   ├── setup.html            # Profile setup and domain selection form
│   ├── dashboard.html        # Main planner progress workspace (milestones, heatmap, AI Coach, and grid)
│   ├── task.html             # Daily checklist logging and self-reflection panel
│   └── profile.html          # Profile settings, schedule tuning, CSV export, and reset commands
├── requirements.txt          # Package dependencies
└── README.md                 # Project instructions
```

---

## Core Features

1. **User Profiling**: Choose from 14 preset domains (studies, coding, fitness, etc.) or a custom category. Define your target experience tier and wake/sleep times.
2. **21-Day Custom Blueprints**: Generates 21 customized daily cards, each containing a **Main Task**, a **Habit Trigger**, and a **Lifestyle Change**.
3. **Task Checklist & Reflections**: Check off tasks and submit daily journal logs via standard POST requests (no JS required).
4. **Interactive Heatmap**: Features a CSS-only visual commit-style heatmap showing daily logging counts.
5. **AI Coach Insights**: Procedural advice generated dynamically based on completion percentages, active levels, and current streaks.
6. **Achievement Badges**: Unlocks badges (e.g. *First Step*, *Streak Starter*, *Week 1 Warrior*) as conditions are met.
7. **CSV Export**: Serves a structured CSV report listing your overall progress and day-by-day task details.

---

## Installation & Running

Ensure you have Python installed, then execute:

```bash
# Install dependencies
pip install flask

# Run the local server
python app.py
```

Open your browser and navigate to `http://127.0.0.1:5000` to start your journey!
