# -*- coding: utf-8 -*-
"""
21-Day Life Upgrade Planner (No-JS Version)
A beginner-friendly, fully functional personal growth web application.
This application uses Python Flask, SQLite, and pure HTML/CSS (NO JavaScript).
All updates, theme settings, and task logging are done via form submissions and routes.
"""

import os
import csv
import io
from datetime import date
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response

app = Flask(__name__)
app.secret_key = "life_upgrade_planner_secret_key_123"

# Database Configuration
DATABASE_DIR = os.path.join(os.path.dirname(__file__), 'database')
DATABASE_PATH = os.path.join(DATABASE_DIR, 'database.db')

def get_db_connection():
    """Establishes a connection to the SQLite database and returns the connection object."""
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema if the tables do not already exist."""
    conn = get_db_connection()
    
    # User Profile table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            domain TEXT NOT NULL,
            level TEXT NOT NULL,
            available_time INTEGER NOT NULL,
            wake_time TEXT NOT NULL,
            sleep_time TEXT NOT NULL,
            theme TEXT DEFAULT 'dark',
            streak INTEGER DEFAULT 0,
            last_active_date TEXT,
            current_day INTEGER DEFAULT 1,
            start_date TEXT NOT NULL
        )
    ''')
    
    # 21-Day tasks and progress logging table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS days_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_id INTEGER NOT NULL,
            day_number INTEGER NOT NULL,
            main_task TEXT NOT NULL,
            main_completed INTEGER DEFAULT 0,
            habit TEXT NOT NULL,
            habit_completed INTEGER DEFAULT 0,
            lifestyle TEXT NOT NULL,
            lifestyle_completed INTEGER DEFAULT 0,
            reflection_prompt TEXT NOT NULL,
            reflection_response TEXT,
            reflection_completed INTEGER DEFAULT 0,
            est_time TEXT NOT NULL,
            date_completed TEXT,
            FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

# Initialize the database immediately on app startup
init_db()

# ----------------------------------------------------
# 21-DAY DETAILED DATASETS FOR CORE DOMAINS
# ----------------------------------------------------
CATEGORIES = {
    'Studies': {
        'tasks': [
            "Set up a dedicated, clean study space free from distractions",
            "Study one difficult topic for {time} minutes using the Pomodoro technique",
            "Create active recall flashcards for the concept you learned yesterday",
            "Perform a 15-minute review session of all flashcards created so far",
            "Explain a complex study topic out loud to an imaginary student",
            "Summarize a difficult textbook chapter in a single page of bullet points",
            "Take a practice quiz or solve 5 sample questions under exam conditions",
            "Organize your study notes into a visual mind-map or logic flow diagram",
            "Study in a new environment (e.g., library, cafe, or outdoor bench)",
            "Identify the weakest area in your subject and read 3 pages about it",
            "Practice the Feynman Technique: write an explanation of a topic as if to a 10-year-old",
            "Do a structured 30-minute revision of your study notes before lunch",
            "Pre-read the next chapter of your syllabus to prepare for future sessions",
            "Study with a timer and log exactly how many minutes you stayed focused",
            "Create a cheat-sheet summarizing formulas or definitions for quick study",
            "Solve a hard problem that you failed to solve in a previous session",
            "Teach a study concept to a family member, friend, or peer",
            "Spend 20 minutes organizing and digitizing your study notes",
            "Take a full review of all study materials covered in the past two weeks",
            "Do a timed trial exam or large problem set to build test stamina",
            "Review your study logs and plan your curriculum for the next month"
        ],
        'habits': [
            "Drink a full glass of water before starting your study block",
            "Do a quick eye stretch: look at something 20 feet away for 20 seconds",
            "Write down your single most important study goal before opening a book",
            "Clear your study desk of all non-essential items before starting",
            "Take a structured 5-minute break for every 25 minutes of studying",
            "Summarize what you learned in 1 sentence immediately after a study block",
            "Log your study hours in your progress tracker immediately after finishing",
            "Write a checklist of tomorrow's study topics before ending the day",
            "Put all study materials in your bag or stack them neatly for tomorrow",
            "Spend 2 minutes breathing deeply before starting a study block",
            "Do 10 jumping jacks during your study breaks to keep energy high",
            "Refrain from opening any non-essential browser tabs while studying",
            "Review your study flashcards first thing in the morning",
            "Note down any distracting thoughts on scrap paper instead of acting on them",
            "Do a light stretch of your neck and shoulders during your break",
            "Reward yourself with a healthy snack after completing your study session",
            "Double-check your calendar for any upcoming deadlines or test dates",
            "Review your formula sheet or core cheat-sheet during a transition period",
            "Write down one thing you are grateful to learn about today",
            "Prepare your study notebook and open the correct page the night before",
            "Clean your keyboard and desk surface with a wipe before studying"
        ],
        'lifestyles': [
            "Keep your smartphone in another room during focused study blocks",
            "Turn off all notifications on your laptop/computer during study time",
            "Avoid eating large, carb-heavy meals right before your study session",
            "Study near a window with natural light or in a well-lit area",
            "Keep a clean workspace: file away old paper and clutter",
            "Establish a fixed 'study start time' and stick to it within 10 minutes",
            "Use physical notebooks and pens instead of typing when summarizing",
            "Listen to instrumental music or white noise instead of songs with lyrics",
            "Avoid drinking caffeine late in the afternoon to protect your sleep",
            "Keep your computer desktop clean and close unrelated app windows",
            "Prepare healthy study snacks like nuts or fruit in advance",
            "Get up and walk around the room for 5 minutes during every long study break",
            "Set your phone on 'Do Not Disturb' or 'Work Mode' during study blocks",
            "Do not check social media or messages until your study block is complete",
            "Designate a specific chair and desk only for studying, never for leisure",
            "Clean your study room to reduce cognitive clutter",
            "Make sure your chair height and computer screen are set ergonomically",
            "Avoid looking at screens during your study breaks; look outside instead",
            "Ensure you get at least 7.5 hours of sleep to consolidate your memory",
            "Spend 10 minutes planning your study agenda for the upcoming week",
            "Reflect on how your study environment affected your concentration"
        ],
        'reflections': [
            "What was the biggest distraction you encountered today, and how can you block it?",
            "How was your concentration level during your study block today?",
            "Did active recall feel harder than passive reading? Why do you think that is?",
            "Which study technique (Pomodoro, flashcards) worked best for you today?",
            "What study concept did you find most interesting or challenging today?",
            "How well did you explain the topic out loud? Where did you stumble?",
            "What did your practice quiz score reveal about your current understanding?",
            "Did mapping your notes visually make the connections clearer?",
            "How did changing your study environment affect your focus and mood?",
            "What is the single biggest bottleneck holding you back in your syllabus?",
            "How did writing an explanation for a child simplify your understanding?",
            "Did revising before lunch help reinforce what you studied in the morning?",
            "Did pre-reading the chapter make the material feel more familiar?",
            "How many minutes of pure, uninterrupted focus did you achieve today?",
            "Did your cheat-sheet help you memorize the material more easily?",
            "What did you learn from analyzing the problem you previously got wrong?",
            "How did teaching others help clarify your own knowledge gaps?",
            "Does a clean desk make you feel more organized and ready to learn?",
            "What is your retention level of the topics you studied two weeks ago?",
            "How did you manage test anxiety during your timed trial today?",
            "How has your study discipline evolved over the past 21 days?"
        ]
    },
    'Coding and Programming': {
        'tasks': [
            "Set up your IDE with a clean theme and configure keyboard shortcuts",
            "Write a simple script or solve a basic coding problem in your target language",
            "Learn about variables, basic data types, and how memory stores them",
            "Write a program that uses conditional logic (if-else statements) to solve a problem",
            "Write a loop (for or while) that iterates through a range and processes data",
            "Build a simple calculator that handles addition, subtraction, and multiplication",
            "Create a list or array of elements and write code to sort or filter them",
            "Write a custom function that takes parameters and performs a task",
            "Build a text-based 'Guess the Number' game with custom difficulty settings",
            "Learn about dictionaries (hash maps) and create a key-value database program",
            "Write a function that returns a value and document it with clean docstrings",
            "Write code to open, read, parse, and close a local text file",
            "Build a simple console-based to-do list manager using arrays or dictionaries",
            "Write code to manipulate strings (reverse, split, concatenate, find patterns)",
            "Build a basic text adventure game with multiple choices and branches",
            "Learn about object-oriented classes and create a class representing a real object",
            "Write code to fetch data from a public API and format the JSON response",
            "Solve 3 easy algorithm puzzles on an online platform (LeetCode/HackerRank)",
            "Refactor a piece of old code to make it cleaner, faster, and more readable",
            "Draft a design and plan the features for a simple final project on paper",
            "Build your final project, push it to GitHub/save it, and write a README file"
        ],
        'habits': [
            "Drink a full glass of water before launching your IDE",
            "Write at least 3 descriptive comments explaining your code logic",
            "Run your code after every 5-10 lines written to catch errors early",
            "Use clear, descriptive variable names instead of single-character variables",
            "Dry-run your loops on paper before coding them into your script",
            "Double-check syntax and formatting spacing before saving your code",
            "Commit your code changes or save a backup copy when finishing a task",
            "Write helper docs or docstrings for every new function you declare",
            "Refrain from copy-pasting code directly from tutorials without typing it yourself",
            "Organize your code structure using neat indentation and line spacing",
            "Read the official language documentation for 5 minutes before searching Google",
            "Log your programming hours or task completion in your journal",
            "Clean up unused variables and draft notes from your code workspace",
            "Avoid looking at social media or chat apps during coding sessions",
            "Stretch your wrists, fingers, and back for 2 minutes every hour of coding",
            "Verify all edge cases (e.g. empty input, negative numbers) in your program",
            "Explain how a function works to yourself or a rubber duck before coding it",
            "Check that your brackets and parentheses are closed correctly before compiling",
            "Review a cheatsheet of keyboard shortcuts for your editor",
            "Clean your monitor and keyboard of dust and fingerprints",
            "Congratulate yourself on solving a bug or completing your daily code session"
        ],
        'lifestyles': [
            "Use dark mode for your code editor to reduce eye strain",
            "Set your phone to silent or leave it in another room during coding blocks",
            "Arrange your screen, keyboard, and chair for optimal typing posture",
            "Close all browser tabs that are not related to your current task",
            "Set a daily coding start time and begin coding within 10 minutes of it",
            "Use blue light filtering glasses or activate night light mode on screens",
            "Stand up and walk away from your desk for 5 minutes during compile/test runs",
            "Avoid eating greasy foods while programming to keep your keyboard clean",
            "Keep a physical notebook next to your keyboard for logic diagrams",
            "Block distracting websites during your focus hours using a host blocker",
            "Batch check notifications/emails at designated times (e.g. 11am and 4pm)",
            "Shut down all work-related programs at your official end-of-day time",
            "Do a 10-minute walk outside during your lunch break to clear your mind",
            "Prepare your workspace and list of tasks the night before",
            "Ensure you sleep in a dark, quiet room to maintain high daily focus",
            "Avoid attending non-essential meetings or calls; ask for text summaries",
            "Listen to brown noise or repetitive focus tracks to block office noise",
            "Set clear daily focus limits and stop working when exhaustion hits",
            "Plan your meals for the week in advance to save daily decision energy",
            "Keep a clean, minimal digital desktop with files filed into logical folders",
            "Reflect on how much more control you have over your time now"
        ],
        'reflections': [
            "What language are you learning, and what is your primary goal for this week?",
            "What compile or runtime bug did you hit today, and how did you resolve it?",
            "How did visualizing variables in memory help you understand data storage?",
            "Did conditional statements make sense? Can you think of a real-world if-else example?",
            "Did your loop execute as many times as you expected, or did you hit an off-by-one error?",
            "How did it feel when your calculator program successfully processed math?",
            "What was the most challenging part of array manipulation today?",
            "Why is wrapping code in reusable functions beneficial for larger projects?",
            "What edge case broke your Guess the Number game, and how did you patch it?",
            "How do dictionaries compare to lists? In what situation is a dictionary better?",
            "What is the difference between returning a value and printing it to the console?",
            "Why is file handling and closing files important in software engineering?",
            "How did you design the user menu for your to-do manager?",
            "What string manipulation function did you find most useful today?",
            "How did you map the branches of your text adventure game?",
            "How does modeling objects with classes help organize complex systems?",
            "What public API did you query, and how did the response JSON look?",
            "Did writing algorithms on paper first help you solve the coding puzzles faster?",
            "How much shorter or more readable did your code become after refactoring?",
            "What is the core feature of your final project, and what tools will you use?",
            "What are you most proud of in the code you wrote over these 21 days?"
        ]
    },
    'Fitness': {
        'tasks': [
            "Perform a 10-minute full body mobility and stretching routine",
            "Take a brisk 20-minute walk outdoors and focus on deep breathing",
            "Complete a basic bodyweight workout: 3 sets of 10 squats and 10 pushups",
            "Hold a plank for 30 seconds, resting and repeating 3 times",
            "Do a lower body stretching routine focusing on hips, hamstrings, and calves",
            "Complete a 15-minute core routine (planks, crunches, bird-dogs)",
            "Take a 30-minute hike or fast walk uphill, keeping your heart rate up",
            "Complete a light upper body session: pushups, chair dips, arm circles",
            "Practice balance: stand on one leg for 60 seconds each side, 3 times",
            "Learn a new dynamic warmup routine and practice it for 10 minutes",
            "Complete 3 sets of 12 bodyweight lunges on each leg, focusing on form",
            "Do a 15-minute high intensity interval routine (jumping jacks, high knees)",
            "Take a long, slow walk for 45 minutes to build aerobic endurance",
            "Complete a full-body flexibility session: hold each static stretch for 30 seconds",
            "Complete a resistance workout: 3 sets of squats, pushups, and lunges",
            "Perform 3 sets of 15 glute bridges, focusing on activation and control",
            "Take an active recovery day: do 20 minutes of gentle yoga or mobility work",
            "Do a timed run or fast walk of 1 mile and record your completion time",
            "Complete a challenging core and stability routine for 20 minutes",
            "Perform a full-body strength challenge: pushups, squats, and planks to failure",
            "Complete a long walk or hike and perform a cool-down stretch"
        ],
        'habits': [
            "Drink a large glass of water immediately upon waking up",
            "Do 5 deep breaths and roll your shoulders before starting your exercise",
            "Stand up and do a quick body stretch after sitting for 45 minutes",
            "Check and log your step count in your fitness log",
            "Drink 500ml of water during your workout session",
            "Put on your workout clothes as soon as you finish your work/study day",
            "Write down how your body feels (scale of 1-10) before exercising",
            "Do 10 calf raises while waiting for your kettle or food to cook",
            "Log your daily exercises and workouts in your progress tracker",
            "Spend 2 minutes shaking out your muscles and cooling down after exercise",
            "Focus on maintaining a straight, active posture when standing or walking",
            "Eat a piece of fresh fruit or vegetable after your workout",
            "Refrain from looking at your phone during your walking exercises",
            "Drink a glass of water before every meal today",
            "Do a 1-minute deep squat hold to improve hip mobility",
            "Roll your ankles and wrists during your work breaks",
            "Review your weekly step average and note it in your journal",
            "Prepare your exercise mat or clean your running shoes the night before",
            "Do a quick neck and shoulder stretch during your afternoon slump",
            "Ensure you drink at least 2.5 liters of water throughout the day",
            "Take a moment to appreciate your body's strength and resilience"
        ],
        'lifestyles': [
            "Walk at least 8,000 steps today; use stairs instead of elevators",
            "Stand up and stretch for 2 minutes every hour you sit at a desk",
            "Walk around during phone calls or meetings instead of sitting",
            "Keep an active, straight back when sitting in your desk chair",
            "Go for a short 10-minute walk outside immediately after lunch",
            "Avoid sitting on the couch for the first 30 minutes after coming home",
            "Park your car further away or get off the transit one stop early",
            "Avoid eating any processed snacks during your active days",
            "Walk or cycle to nearby errands instead of driving",
            "Wear comfortable shoes that encourage you to walk and move naturally",
            "Keep your workout gear in a visible, easy-to-grab location",
            "Go to bed 15 minutes earlier to allow muscle recovery and growth",
            "Spend at least 15 minutes in nature during your daily walk",
            "Do not consume sugary drinks or sodas; substitute with water or tea",
            "Spend your evening break walking with a friend or listening to a podcast",
            "Limit stationary screen time (TV, games) to under 2 hours today",
            "Make sure you stretch your hip flexors, which get tight from sitting",
            "Keep a water bottle at your desk as a constant visual cue to hydrate",
            "Ensure you sleep in a dark, cool room to maximize physical recovery",
            "Plan your physical activities and workouts for the upcoming week",
            "Reflect on how your physical energy levels have changed over 21 days"
        ],
        'reflections': [
            "How flexible do your joints feel today compared to last week?",
            "Did walking outdoors help clear your mind? What did you observe?",
            "Which muscles feel the most fatigued after your bodyweight workout?",
            "How long were you able to hold your plank? Did your form break?",
            "Did stretching your calves and hips release tension in your lower back?",
            "How does your core strength feel when standing or walking?",
            "What was the most challenging part of walking uphill today?",
            "How did your upper body workout feel? Did you manage clean pushups?",
            "How was your balance on one leg? Was one side easier than the other?",
            "Did a dynamic warmup make your exercises feel smoother and safer?",
            "Did lunges feel stable or shaky? How can you improve your balance?",
            "How did high intensity intervals affect your heart rate and stamina?",
            "Did your mind wander or stay focused during your 45-minute walk?",
            "What area of your body feels the tightest during static stretching?",
            "Did you feel stronger during today's resistance workout than on Day 3?",
            "Did you feel your glutes activate during the bridges today?",
            "Did active recovery and yoga help reduce soreness from yesterday?",
            "How did your 1-mile time compare to your expectations?",
            "How did your posture feel during your core work today?",
            "How did pushing yourself to failure change your mental limits?",
            "How has your physical fitness and morning energy level improved?"
        ]
    },
    'Productivity': {
        'tasks': [
            "Identify and write down your top 3 high-priority tasks for the day",
            "Do a 'brain dump': write all tasks, worries, and ideas on a blank sheet",
            "Complete your most difficult task first thing in the morning (Eat the Frog)",
            "Organize your desktop, files, and email inbox to reach 'Inbox Zero'",
            "Time-block your entire day in hourly increments and stick to the plan",
            "Execute a 25-minute Pomodoro session with single-minded focus",
            "Batch-process all minor admin tasks (replies, billing, cleaning) in 1 block",
            "Review your weekly goals and align your daily tasks to match them",
            "Do a digital audit: uninstall unused apps, turn off unnecessary notifications",
            "Write a checklist of tomorrow's tasks before you finish today's work",
            "Define your 'Stop Work' boundary time and shut down all tasks then",
            "Perform a 15-minute mid-day review: check progress and adjust your schedule",
            "Do a physical workspace clean-up: wipe desk, organize wires, clear papers",
            "Apply the 2-Minute Rule: if a task takes under 2 mins, do it immediately",
            "Plan your week ahead: block time for core tasks, breaks, and buffer hours",
            "Perform a focused work sprint: work for 50 minutes, then rest for 10 minutes",
            "Identify your peak focus hours of the day and schedule core work then",
            "Review all commitments and say 'no' to 1 non-essential task or project",
            "Create templates or checklists for tasks you repeat often to save time",
            "Audit your time: write down what you did every hour to find time-wastes",
            "Do a final review of your 21-day productivity patterns and adjust"
        ],
        'habits': [
            "Write down your daily top task on a sticky note and place it in view",
            "Start your work session by closing all unrelated browser windows",
            "Set a timer before starting a task to keep yourself accountable",
            "Clear your physical desk of everything except your active project",
            "Write down distracting thoughts on a separate pad instead of switching tasks",
            "Take a deep breath and relax your shoulders when starting a new task",
            "Log your completed tasks in your planner immediately after finishing",
            "Verify that your phone is placed face-down or silent before working",
            "Clean your workspace for 2 minutes before ending your workday",
            "Ask yourself: 'Is this the best use of my time right now?' every few hours",
            "Do not check email or messages for the first 30 minutes of your workday",
            "Take a 5-minute movement break between focused work sessions",
            "Prepare your task list for tomorrow before closing your computer",
            "Review your progress sheet and celebrate completing your top priority",
            "Limit your daily to-do list to 5 items maximum to avoid overwhelm",
            "Stand up and drink a glass of water when you finish a work block",
            "Group similar small tasks together rather than doing them randomly",
            "Double-check your calendar for tomorrow before finishing your day",
            "Write down 1 distraction you successfully avoided today",
            "Clean your monitor screen and sanitise your work area",
            "Reflect on one thing that made you feel accomplished today"
        ],
        'lifestyles': [
            "Turn off all non-human notifications on your phone (news, games, socials)",
            "Do not multitask; focus on a single screen and task at a time",
            "Work from a designated space that is separate from where you relax",
            "Keep your workspace well-lit and well-ventilated to prevent drowsiness",
            "Avoid checking your phone first thing in the morning; wait 30 minutes",
            "Set clear boundaries with family or roommates during your work blocks",
            "Keep a notebook next to you to capture random ideas without distracting you",
            "Avoid sugar and heavy carbs during lunch to prevent afternoon slumps",
            "Set your computer screen to a comfortable height to avoid neck fatigue",
            "Block distracting websites during your focus hours using a host blocker",
            "Batch check notifications/emails at designated times (e.g. 11am and 4pm)",
            "Shut down all work-related programs at your official end-of-day time",
            "Do a 10-minute walk outside during your lunch break to clear your mind",
            "Prepare your workspace and list of tasks the night before",
            "Ensure you sleep in a dark, quiet room to maintain high daily focus",
            "Avoid attending non-essential meetings or calls; ask for text summaries",
            "Listen to brown noise or repetitive focus tracks to block office noise",
            "Set clear daily focus limits and stop working when exhaustion hits",
            "Plan your meals for the week in advance to save daily decision energy",
            "Keep a clean, minimal digital desktop with files filed into logical folders",
            "Reflect on how much more control you have over your time now"
        ],
        'reflections': [
            "What were your top 3 tasks today, and did you finish them? If not, why?",
            "What thoughts or tasks came out during your brain dump? Did it help?",
            "How did it feel to finish your hardest task first? Did it relieve pressure?",
            "How does a clean, organized inbox and desktop affect your mental space?",
            "Did your time-block schedule match your actual day? Where did it slip?",
            "Were you able to focus for a full 25-minute Pomodoro? What distracted you?",
            "Did batching small tasks save you energy compared to scattered work?",
            "Do your daily actions align with your long-term life and career goals?",
            "How many notification badges did you clear during your digital audit?",
            "Did preparing tomorrow's list tonight make you sleep or relax easier?",
            "Did setting a 'Stop Work' time help you enjoy your evening guilt-free?",
            "How did your mid-day review help you correct course for the afternoon?",
            "Does your clean physical desk make you feel more motivated to start work?",
            "How many 2-minute tasks did you complete today instead of putting them off?",
            "Did planning your week ahead reduce your daily decision fatigue?",
            "How did a longer 50-minute focus sprint compare to a 25-minute Pomodoro?",
            "What time of day did you feel most alert and productive today?",
            "What non-essential task did you refuse today, and how did it feel?",
            "Did templates or checklists speed up your routine tasks today?",
            "Where did you waste the most time today, and how can you prevent it tomorrow?",
            "How has your productivity, focus, and time discipline improved in 21 days?"
        ]
    },
    'Mental Wellness': {
        'tasks': [
            "Write a journal entry about your current thoughts and emotions",
            "Practice a 5-minute deep breathing or mindfulness exercise",
            "Write down 3 specific things you are grateful for today and why",
            "Take a quiet 15-minute walk in nature without any devices or music",
            "Write a letter of appreciation to someone who has helped you in life",
            "Do a body scan meditation: focus on relaxing each muscle group in turn",
            "Declutter one area of your room to create a calming space",
            "Write down 3 of your strengths and a time you demonstrated each",
            "Disconnect from all news and media for the entire day",
            "Spend 15 minutes doing a creative hobby (drawing, writing, playing music)",
            "Write down a stressful thought and challenge it with objective facts",
            "Practice saying 'no' to an activity or commitment that drains you",
            "Spend 10 minutes sitting in complete silence, focusing only on sounds",
            "Write down your core values and how you lived them today",
            "Practice self-compassion: write a supportive letter to yourself",
            "Engage in a 20-minute stretching or gentle yoga routine",
            "Reach out to an old friend or family member for a warm conversation",
            "Create a list of activities that bring you joy and do one of them today",
            "Reflect on a past mistake and write down what you learned, then forgive yourself",
            "Design a relaxing evening routine that helps you wind down",
            "Review your mental wellness logs and write a statement of self-appreciation"
        ],
        'habits': [
            "Take 3 deep, slow breaths before checking your phone in the morning",
            "Smile at yourself in the mirror for 10 seconds to start the day",
            "Write down 1 positive affirmation for the day in your journal",
            "Drink a warm cup of herbal tea or water in calm silence",
            "Identify one negative self-talk phrase and reframe it positively",
            "Pause and note down 1 pleasant detail in your surroundings",
            "Take a 2-minute stretch break to release tension in your shoulders",
            "Write down one small success you had today before sleeping",
            "Place your hand on your heart and take 5 slow breaths when stressed",
            "Express gratitude to someone you interact with today",
            "Spend 2 minutes reflecting on a happy memory first thing in the morning",
            "Gently correct yourself when you start criticizing your progress",
            "Listen to a calming song and focus entirely on the instruments",
            "Write down 1 worry and place it in a 'worry box' to review later",
            "Wash your face with cold water to refresh your mind during slumps",
            "Take a slow, deep breath before reacting to a frustrating event",
            "Acknowledge your efforts and say 'I did my best today' before bed",
            "Prepare a clean, relaxing sleeping space by making your bed",
            "Spend 5 minutes journaling your thoughts without editing them",
            "Write down one boundary you set or maintained today",
            "Take a moment to simply sit and breathe without trying to achieve anything"
        ],
        'lifestyles': [
            "Avoid looking at screens for the first 30 minutes of your day",
            "Turn off notifications for social media apps permanently",
            "Keep a journal on your nightstand to write in before sleeping",
            "Spend at least 15 minutes in natural sunlight during the day",
            "Limit your screen time in the evening to improve sleep quality",
            "Create a cozy, quiet corner in your room dedicated to relaxation",
            "Avoid drinking caffeine after 2:00 PM to protect your nervous system",
            "Spend time in nature or near plants to reduce stress hormones",
            "Avoid checking work messages or emails during your personal time",
            "Establish a regular sleep schedule to support your brain health",
            "Prepare healthy, home-cooked meals that nourish your body and mind",
            "Reduce contact with people or environments that drain your energy",
            "Listen to natural sounds (rain, ocean waves) during your wind-down time",
            "Keep your sleeping room clean and free of work-related clutter",
            "Practice eating one meal in complete silence, focusing on the taste",
            "Engage in regular, gentle movement to release physical tension",
            "Avoid gossiping or consuming negative news today",
            "Drink plenty of water to maintain brain hydration and cognitive function",
            "Decorate your space with items that bring you peace (photos, art, plants)",
            "Plan a day of complete rest and leisure for the upcoming weekend",
            "Reflect on how your inner dialogue has become kinder over 21 days"
        ],
        'reflections': [
            "What emotions did you feel most strongly today, and what triggered them?",
            "Did breathing deeply help you feel more grounded? How did it feel?",
            "What did writing down your gratitudes reveal about your current life?",
            "How did your mind feel during your silent walk in nature?",
            "How did it feel to express appreciation to someone else today?",
            "Where in your body do you hold the most tension, and did the scan release it?",
            "How does a clean, organized physical space affect your peace of mind?",
            "How did recognizing your strengths make you feel about your capabilities?",
            "Did disconnecting from media make you feel more or less anxious? Why?",
            "How did engaging in a creative hobby change your focus and mood?",
            "Did challenging your stressful thought with facts reduce its intensity?",
            "How did it feel to set a boundary and say no today?",
            "Was sitting in complete silence difficult for you? What thoughts arose?",
            "How did you live in alignment with your core values today?",
            "Did writing a kind letter to yourself feel natural or awkward? Why?",
            "How does your body feel after yoga/stretching compared to sitting?",
            "How did connecting with a loved one affect your sense of belonging?",
            "What simple activity brought you the most joy today, and why?",
            "Were you able to forgive yourself for a past mistake? How does it feel?",
            "Did your evening routine help you sleep more peacefully?",
            "How has your self-compassion and mental resilience changed in 21 days?"
        ]
    }
}

# General Fallback templates for categories not explicitly detailed (e.g., Reading Habit, Relationships, Career Growth, Time Management, Nutrition, Sleep, custom categories)
FALLBACK_TEMPLATES = {
    'tasks': [
        "Write down your specific goals for {domain} and define what success looks like",
        "Research and read an informative article or guide about {domain}",
        "Identify 3 key areas of {domain} you want to improve and list actionable steps",
        "Set up a dedicated space, folder, or routine to support your {domain} journey",
        "Spend 20 minutes practicing the absolute basics of {domain}",
        "Review your current habits related to {domain} and note areas of friction",
        "Take a small, uncomfortable action today to push your boundaries in {domain}",
        "Create a checklist or cheatsheet of important rules or steps for {domain}",
        "Analyze a role model or expert in {domain} and list 3 habits they practice",
        "Perform a 30-minute focused session dedicated strictly to practicing {domain}",
        "Audit the tools, books, or resources you are using to learn {domain}",
        "Organize your materials, notes, or schedules related to {domain}",
        "Find a helper or peer in {domain} and discuss a concept or share progress",
        "Create a list of common mistakes in {domain} and how you can avoid them",
        "Test your skills or knowledge in {domain} with a small challenge or review",
        "Refactor your approach: find a faster, simpler way to practice {domain}",
        "Teach a basic concept of {domain} to someone else or explain it out loud",
        "Review your performance in {domain} over the past 2 weeks and adjust",
        "Create a visual guide or summary map of your progress in {domain}",
        "Dedicate an hour to a large, focused challenge or session in {domain}",
        "Establish your future plan to continue growing in {domain} after this challenge"
    ],
    'habits': [
        "Drink a glass of water before starting your {domain} activity",
        "Spend 2 minutes breathing deeply to focus your mind on {domain}",
        "Write down your main target for {domain} on a sticky note",
        "Clear your immediate desk or environment before working on {domain}",
        "Log your progress in your journal as soon as you finish your session",
        "Spend 5 minutes reviewing your notes or rules for {domain} in the morning",
        "Avoid check-lists and phone notifications while practicing {domain}",
        "Perform a 1-minute stretch to reset your body before starting {domain}",
        "Write down 1 thing you did well in {domain} today",
        "Double-check your schedule for tomorrow to ensure time for {domain}",
        "Take a short walk to reflect on your progress in {domain}",
        "Refrain from multitasking during your dedicated {domain} session",
        "Review one key tip or technique for {domain} before eating lunch",
        "Clean up your tools or digital files related to {domain} when done",
        "Take 3 deep breaths before responding to any setbacks in {domain}",
        "Spend 5 minutes reading documentation or guides about {domain}",
        "Note down any distractions you avoided during your practice",
        "Write down 1 question or topic you want to research about {domain} tomorrow",
        "Acknowledge your progress in {domain} with a small positive statement",
        "Set out your books or tools for {domain} the night before",
        "Take a moment to appreciate your consistency and growth in {domain}"
    ],
    'lifestyles': [
        "Keep your phone in another room or on silent during {domain} blocks",
        "Establish a regular start time for your daily {domain} practice",
        "Create a quiet, clean physical environment for working on {domain}",
        "Avoid checking social media or messages until your {domain} task is done",
        "Get at least 7.5 hours of sleep to support learning and habit formation",
        "Limit distractions in your room (turn off TV, music with lyrics, etc.)",
        "Spend 10 minutes in nature or fresh air to clear your mind today",
        "Keep a notebook next to you to write down distracting thoughts",
        "Avoid heavy or sugary foods before working on {domain}",
        "Let your family or friends know you are busy during your {domain} session",
        "Keep your digital desktop and browser tabs clean and minimal",
        "Spend 15 minutes in natural sunlight to boost your daily focus",
        "Ensure your work chair and lighting are ergonomically friendly",
        "Do not drink caffeine late in the day to maintain good sleep quality",
        "Set a boundary to end your work or study day on time tonight",
        "Batch check your messages and notifications at specific times",
        "Spend 5 minutes decluttering your desk or room before evening",
        "Keep a glass of water next to you during your {domain} blocks",
        "Write down your tasks for the next day before sleeping",
        "Avoid screens for the final 30 minutes of your night",
        "Reflect on how your lifestyle habits support your growth in {domain}"
    ],
    'reflections': [
        "What is your primary goal for {domain}, and why is it important to you?",
        "What was the main challenge you faced while practicing {domain} today?",
        "Did you stay focused during your {domain} session today? What helped or hindered?",
        "How did your environment affect your practice of {domain} today?",
        "What is one thing you learned or improved in {domain} today?",
        "How do you feel when you push past the initial resistance to practice {domain}?",
        "What common pitfall in {domain} did you avoid or run into today?",
        "Does having a clean space help you focus more on {domain}?",
        "Who is someone you admire in {domain}, and what can you learn from them?",
        "How has your confidence in {domain} changed since Day 1?",
        "What is the most useful tool or resource you used for {domain} today?",
        "Did organizing your files or tools make a difference in your workflow?",
        "How did explaining a concept about {domain} help solidify your understanding?",
        "What is the single biggest block in your progress with {domain} right now?",
        "Did you notice any improvement in your speed or comfort with {domain} today?",
        "How did setting a boundary help you focus on {domain} today?",
        "What did you learn from analyzing your mistakes in {domain} today?",
        "How has consistency in {domain} affected your overall daily discipline?",
        "What is your plan to handle setbacks in {domain} in the future?",
        "What was your biggest success in {domain} this week?",
        "How has your knowledge, habit, and discipline in {domain} upgraded in 21 days?"
    ]
}

# ----------------------------------------------------
# 21 DAYS MOTIVATIONAL QUOTES DATASET
# ----------------------------------------------------
MOTIVATIONAL_QUOTES = [
    ("The secret of getting ahead is getting started.", "Mark Twain"),
    ("It is not that we have a short time to live, but that we waste a lot of it.", "Seneca"),
    ("Quality is not an act, it is a habit.", "Aristotle"),
    ("Small daily improvements over time lead to stunning results.", "Robin Sharma"),
    ("We are what we repeatedly do. Excellence, then, is not an act, but a habit.", "Will Durant"),
    ("Focus on progress, not perfection.", "Bill Jackson"),
    ("Energy and persistence conquer all things.", "Benjamin Franklin"),
    ("The only place where success comes before work is in the dictionary.", "Vidal Sassoon"),
    ("You do not rise to the level of your goals. You fall to the level of your systems.", "James Clear"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("It is not the mountain we conquer, but ourselves.", "Sir Edmund Hillary"),
    ("He who has a why to live can bear almost any how.", "Friedrich Nietzsche"),
    ("Act as if what you do makes a difference. It does.", "William James"),
    ("The successful warrior is the average person, with laser-like focus.", "Bruce Lee"),
    ("Habit is common sense in action.", "Annette Vallon"),
    ("Continuous improvement is better than delayed perfection.", "Mark Twain"),
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
    ("Don't count the days, make the days count.", "Muhammad Ali"),
    ("The threshold of great change is often marked by quiet, persistent effort.", "Unknown"),
    ("If you are tired, learn to rest, not to quit.", "Banksy"),
    ("You have successfully completed 21 days! The path of self-mastery has just begun.", "Marcus Aurelius")
]

# ----------------------------------------------------
# APPLICATION HELPER OPERATIONS
# ----------------------------------------------------
def get_active_profile():
    """
    Returns the active user profile dictionary from the SQLite database.
    Checks the session for a profile_id first. If absent or invalid, it fetches
    the most recently created profile in the database, updating the session accordingly.
    Returns None if no profile exists.
    """
    profile_id = session.get('profile_id')
    conn = get_db_connection()
    if profile_id:
        profile = conn.execute('SELECT * FROM profiles WHERE id = ?', (profile_id,)).fetchone()
        if profile:
            conn.close()
            return profile
            
    # Session ID not found/invalid, try finding latest profile in DB
    profile = conn.execute('SELECT * FROM profiles ORDER BY id DESC LIMIT 1').fetchone()
    if profile:
        session['profile_id'] = profile['id']
        session['theme'] = profile['theme']
        conn.close()
        return profile
        
    conn.close()
    return None

def generate_days_for_profile(profile_id, domain, available_time):
    """
    Fills the database days_tasks log table with 21 structured days of tasks for a new profile.
    Pulls customized content from CATEGORIES if available, falling back to format-ready
    FALLBACK_TEMPLATES for other/custom categories.
    """
    # Look for exact category key matches (case-insensitive)
    category_key = None
    for k in CATEGORIES.keys():
        if k.lower() == domain.lower():
            category_key = k
            break
            
    conn = get_db_connection()
    for day in range(1, 22):
        if category_key:
            # Custom detailed domain tasks exist
            main_task = CATEGORIES[category_key]['tasks'][day-1].replace('{time}', str(available_time))
            habit = CATEGORIES[category_key]['habits'][day-1]
            lifestyle = CATEGORIES[category_key]['lifestyles'][day-1]
            reflection_prompt = CATEGORIES[category_key]['reflections'][day-1]
        else:
            # Generate fallback dynamic category prompts
            main_task = FALLBACK_TEMPLATES['tasks'][day-1].format(domain=domain).replace('{time}', str(available_time))
            habit = FALLBACK_TEMPLATES['habits'][day-1].format(domain=domain)
            lifestyle = FALLBACK_TEMPLATES['lifestyles'][day-1].format(domain=domain)
            reflection_prompt = FALLBACK_TEMPLATES['reflections'][day-1].format(domain=domain)
            
        est_time = f"{available_time} mins"
        
        conn.execute('''
            INSERT INTO days_tasks (profile_id, day_number, main_task, main_completed, habit, habit_completed, lifestyle, lifestyle_completed, reflection_prompt, reflection_completed, est_time)
            VALUES (?, ?, ?, 0, ?, 0, ?, 0, ?, 0, ?)
        ''', (profile_id, day, main_task, habit, lifestyle, reflection_prompt, est_time))
        
    conn.commit()
    conn.close()

def recalculate_streak_and_current_day(profile_id):
    """
    Computes and updates user stats (active streak and current day) based on database entries.
    A day is complete when the main task, habit, lifestyle, and reflection response are completed.
    The current active day is set to the first day that is not fully completed.
    The streak represents the number of consecutive completed days starting from Day 1.
    """
    conn = get_db_connection()
    tasks = conn.execute('''
        SELECT day_number, main_completed, habit_completed, lifestyle_completed, reflection_completed 
        FROM days_tasks 
        WHERE profile_id = ? 
        ORDER BY day_number ASC
    ''', (profile_id,)).fetchall()
    
    streak = 0
    current_day = 21
    found_current = False
    
    for t in tasks:
        day_complete = (t['main_completed'] and t['habit_completed'] and t['lifestyle_completed'] and t['reflection_completed'])
        if day_complete:
            streak += 1
        else:
            if not found_current:
                current_day = t['day_number']
                found_current = True
                
    if not found_current:
        # All days completed
        current_day = 21
        
    conn.execute('UPDATE profiles SET streak = ?, current_day = ? WHERE id = ?', (streak, current_day, profile_id))
    conn.commit()
    conn.close()

def generate_ai_coach_insight(completion_pct, streak, domain, level):
    """
    Procedural AI-generated suggestion model based on completion percentage, streak metrics,
    difficulty levels, and selected categories. Returns custom coaching feedback.
    """
    coaching_advice = ""
    
    # Analyze completion percentage
    if completion_pct == 100:
        coaching_advice += f"👑 AI Coach: Sensational progress! You are currently operating at a perfect 100% completion score in your {domain} journey. Your systems are flawless, and you have fully mastered this {level} path. "
    elif completion_pct >= 75:
        coaching_advice += f"🌟 AI Coach: Excellent commitment! Your completion rate is {completion_pct}%. You are showing high consistency in {domain}. "
        if level == "Beginner":
            coaching_advice += "Since you are cruising through the beginner tasks, pay closer attention to how these habits integrate into your mornings. "
        elif level == "Advanced":
            coaching_advice += "At this advanced tier, consistency is tough, but you are performing admirably. Don't compromise on your sleep schedule!"
    elif completion_pct >= 40:
        coaching_advice += f"📈 AI Coach: Stable effort! You have completed {completion_pct}% of your components. You are making real progress in {domain}, but you occasionally skip habits or reflection prompts. "
        coaching_advice += "Try to establish a non-negotiable study/practice block immediately after waking or after work to close the gap."
    else:
        coaching_advice += f"⚠️ AI Coach: Consistency alert. Your completion score stands at {completion_pct}%. Starting a new routine in {domain} is naturally high in friction. "
        coaching_advice += "Do not worry about perfect scores; aim to finish just the 'Habit' and 'Lifestyle' changes today. Keep it simple and break the barrier."

    # Analyze streak
    if streak >= 7:
        coaching_advice += f" You have maintained a powerful {streak}-day streak! This builds neuroplastic pathways. Keep this flame alive!"
    elif streak >= 3:
        coaching_advice += f" You are on a {streak}-day streak. The momentum is starting to stack up. Guard your streak today!"
    elif completion_pct > 0 and streak == 0:
        coaching_advice += " You completed some tasks but missed components on other days, breaking your streak. Complete all four daily items today to start a fresh streak!"
        
    return coaching_advice

# ----------------------------------------------------
# FLASK CONTEXT PROCESSOR & ROUTING
# ----------------------------------------------------
@app.context_processor
def inject_global_vars():
    """Automatically provides the active theme configuration and active profile to all templates."""
    theme = session.get('theme', 'dark')
    profile = None
    profile_id = session.get('profile_id')
    if profile_id:
        try:
            conn = get_db_connection()
            profile = conn.execute('SELECT * FROM profiles WHERE id = ?', (profile_id,)).fetchone()
            conn.close()
        except Exception:
            pass
    return dict(theme=theme, profile=profile)

@app.route('/')
def index():
    """Homepage route. Redirects to the dashboard if a profile already exists, otherwise shows the landing page."""
    profile = get_active_profile()
    if profile:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/setup', methods=['GET', 'POST'])
def setup():
    """User profile setup route. Handles the form POST to configure domain, level, and wake/sleep times."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        domain_choice = request.form.get('domain', 'Studies')
        custom_domain = request.form.get('custom_domain', '').strip()
        level = request.form.get('level', 'Beginner')
        available_time = int(request.form.get('available_time', 30))
        wake_time = request.form.get('wake_time', '07:00')
        sleep_time = request.form.get('sleep_time', '22:30')
        
        # Decide domain name
        domain = custom_domain if domain_choice == 'Custom Domain' and custom_domain else domain_choice
        
        if not name:
            flash("Please enter your name to start the journey.", "error")
            return render_template('setup.html')
            
        start_date = date.today().isoformat()
        
        # Save profile to SQLite
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO profiles (name, domain, level, available_time, wake_time, sleep_time, theme, streak, current_day, start_date)
            VALUES (?, ?, ?, ?, ?, ?, 'dark', 0, 1, ?)
        ''', (name, domain, level, available_time, wake_time, sleep_time, start_date))
        profile_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Generate 21 days of activities
        generate_days_for_profile(profile_id, domain, available_time)
        
        # Set session details
        session['profile_id'] = profile_id
        session['theme'] = 'dark'
        
        flash(f"Welcome, {name}! Your 21-Day {domain} Upgrade Journey has begun!", "success")
        return redirect(url_for('dashboard'))
        
    return render_template('setup.html')

@app.route('/dashboard')
def dashboard():
    """Renders the main progress control dashboard, including metrics, badges, weekly heatmap, and active quotes."""
    profile = get_active_profile()
    if not profile:
        return redirect(url_for('setup'))
        
    conn = get_db_connection()
    tasks = conn.execute('SELECT * FROM days_tasks WHERE profile_id = ? ORDER BY day_number ASC', (profile['id'],)).fetchall()
    conn.close()
    
    total_items = len(tasks) * 4 # 21 days * 4 components = 84 items
    completed_items = 0
    completed_days_count = 0
    
    completed_habits = 0
    completed_tasks = 0
    completed_lifestyles = 0
    completed_reflections = 0
    
    days_data = []
    current_day = 21
    found_current = False
    
    for t in tasks:
        day_completed_components = 0
        if t['main_completed']:
            completed_items += 1
            day_completed_components += 1
            completed_tasks += 1
        if t['habit_completed']:
            completed_items += 1
            day_completed_components += 1
            completed_habits += 1
        if t['lifestyle_completed']:
            completed_items += 1
            day_completed_components += 1
            completed_lifestyles += 1
        if t['reflection_completed']:
            completed_items += 1
            day_completed_components += 1
            completed_reflections += 1
            
        is_day_complete = (day_completed_components == 4)
        if is_day_complete:
            completed_days_count += 1
            
        if not is_day_complete and not found_current:
            current_day = t['day_number']
            found_current = True
            
        days_data.append({
            'day_number': t['day_number'],
            'main_task': t['main_task'],
            'main_completed': t['main_completed'],
            'habit': t['habit'],
            'habit_completed': t['habit_completed'],
            'lifestyle': t['lifestyle'],
            'lifestyle_completed': t['lifestyle_completed'],
            'reflection_prompt': t['reflection_prompt'],
            'reflection_completed': t['reflection_completed'],
            'is_complete': is_day_complete,
            'completed_count': day_completed_components
        })
        
    if not found_current:
        # All days completed
        current_day = 21
        
    completion_pct = int((completed_items / total_items) * 100) if total_items > 0 else 0
    
    # Recalculate streak
    streak = 0
    for d in days_data:
        if d['is_complete']:
            streak += 1
        else:
            break
            
    # Sync current day and streak with profile details in SQLite
    if streak != profile['streak'] or current_day != profile['current_day']:
        conn = get_db_connection()
        conn.execute('UPDATE profiles SET streak = ?, current_day = ? WHERE id = ?', (streak, current_day, profile['id']))
        conn.commit()
        conn.close()
        
    # Get daily motivational quote corresponding to current challenge day
    quote_text, quote_author = MOTIVATIONAL_QUOTES[min(current_day - 1, 20)]
    
    # Set weekly encouragement message
    if current_day <= 7:
        weekly_msg = "You are laying the foundation of your journey. Small victories build massive momentum!"
    elif current_day <= 14:
        weekly_msg = "Week 2! The initial excitement might fade, but discipline is what keeps you going. Stay strong!"
    else:
        weekly_msg = "The home stretch! Your habits are hardening into lifestyle changes. Finish like a champion!"
        
    # Generate dynamic AI coach insight
    ai_coach_text = generate_ai_coach_insight(completion_pct, streak, profile['domain'], profile['level'])
    
    # Badges configurations
    badges = [
        {
            'id': 'first_step',
            'name': 'First Step',
            'desc': 'Completed Day 1 of the challenge.',
            'icon': '🌱',
            'unlocked': days_data[0]['is_complete'] if len(days_data) > 0 else False
        },
        {
            'id': 'streak_starter',
            'name': 'Streak Starter',
            'desc': 'Maintained a 3-day completion streak.',
            'icon': '🔥',
            'unlocked': streak >= 3
        },
        {
            'id': 'week1_warrior',
            'name': 'Week 1 Warrior',
            'desc': 'Completed the entire first week (7 days).',
            'icon': '🛡️',
            'unlocked': all(d['is_complete'] for d in days_data[:7]) if len(days_data) >= 7 else False
        },
        {
            'id': 'mindful_reflector',
            'name': 'Mindful Reflector',
            'desc': 'Submitted at least 5 daily reflections.',
            'icon': '🧠',
            'unlocked': completed_reflections >= 5
        },
        {
            'id': 'habit_master',
            'name': 'Habit Master',
            'desc': 'Maintained 15+ individual habits.',
            'icon': '⚡',
            'unlocked': completed_habits >= 15
        },
        {
            'id': 'life_upgraded',
            'name': 'Life Upgraded',
            'desc': 'Completed all 21 days of the challenge!',
            'icon': '👑',
            'unlocked': completed_days_count == 21
        }
    ]
    
    # Pre-select domain-specific suggestions for side panel suggestions area
    suggestions = []
    category_key = None
    for k in CATEGORIES.keys():
        if k.lower() == profile['domain'].lower():
            category_key = k
            break
            
    if category_key:
        # Load unique domain lifestyle suggestions from our datasets
        suggestions = CATEGORIES[category_key]['lifestyles'][:4]
    else:
        # Fallback suggestions
        suggestions = [
            f"Establish a regular start time for your daily {profile['domain']} practice.",
            f"Keep your phone in another room or on silent during {profile['domain']} blocks.",
            f"Limit distractions around you (turn off browser tabs, TV, background news).",
            f"Ensure you drink plenty of water and stand up to stretch between blocks."
        ]

    return render_template(
        'dashboard.html',
        days=days_data,
        completion_pct=completion_pct,
        completed_days_count=completed_days_count,
        total_habits_maintained=completed_habits,
        total_tasks_completed=completed_tasks,
        streak=streak,
        current_day=current_day,
        quote_text=quote_text,
        quote_author=quote_author,
        weekly_msg=weekly_msg,
        ai_coach_text=ai_coach_text,
        badges=badges,
        suggestions=suggestions
    )

@app.route('/day/<int:day_number>')
def view_day(day_number):
    """Renders details, checklist, and reflection form for a specific day of the challenge."""
    profile = get_active_profile()
    if not profile:
        return redirect(url_for('setup'))
        
    if day_number < 1 or day_number > 21:
        flash("Invalid day number selected.", "error")
        return redirect(url_for('dashboard'))
        
    conn = get_db_connection()
    task = conn.execute('SELECT * FROM days_tasks WHERE profile_id = ? AND day_number = ?', (profile['id'], day_number)).fetchone()
    conn.close()
    
    if not task:
        flash("No tasks found for the selected day.", "error")
        return redirect(url_for('dashboard'))
        
    return render_template('task.html', task=task)

@app.route('/day/<int:day_number>/save', methods=['POST'])
def save_day_progress(day_number):
    """Handles submission of the day's tasks completion checkboxes and reflection response."""
    profile = get_active_profile()
    if not profile:
        return redirect(url_for('setup'))
        
    if day_number < 1 or day_number > 21:
        return redirect(url_for('dashboard'))
        
    main_completed = 1 if request.form.get('main_completed') else 0
    habit_completed = 1 if request.form.get('habit_completed') else 0
    lifestyle_completed = 1 if request.form.get('lifestyle_completed') else 0
    reflection_response = request.form.get('reflection_response', '').strip()
    reflection_completed = 1 if reflection_response else 0
    
    # Calculate date completed
    date_completed = None
    if main_completed and habit_completed and lifestyle_completed and reflection_completed:
        from datetime import date
        date_completed = date.today().isoformat()
        
    conn = get_db_connection()
    conn.execute('''
        UPDATE days_tasks 
        SET main_completed = ?, habit_completed = ?, lifestyle_completed = ?, 
            reflection_response = ?, reflection_completed = ?, date_completed = ?
        WHERE profile_id = ? AND day_number = ?
    ''', (main_completed, habit_completed, lifestyle_completed, reflection_response, reflection_completed, date_completed, profile['id'], day_number))
    conn.commit()
    conn.close()
    
    # Trigger active profile recalculations for streak and current active day
    recalculate_streak_and_current_day(profile['id'])
    
    flash(f"Day {day_number} updates saved successfully!", "success")
    return redirect(url_for('view_day', day_number=day_number))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    """Renders user setup statistics and supports changing schedules/theme preferences."""
    profile = get_active_profile()
    if not profile:
        return redirect(url_for('setup'))
        
    if request.method == 'POST':
        # Update schedule settings
        name = request.form.get('name', '').strip()
        wake_time = request.form.get('wake_time', '07:00')
        sleep_time = request.form.get('sleep_time', '22:30')
        
        if not name:
            flash("Name cannot be left empty.", "error")
            return redirect(url_for('profile'))
            
        conn = get_db_connection()
        conn.execute('UPDATE profiles SET name = ?, wake_time = ?, sleep_time = ? WHERE id = ?', (name, wake_time, sleep_time, profile['id']))
        conn.commit()
        conn.close()
        
        flash("Profile settings updated successfully!", "success")
        return redirect(url_for('profile'))
        
    return render_template('profile.html')

@app.route('/toggle-theme', methods=['POST'])
def toggle_theme():
    """Route to toggle UI mode between light and dark themes using session/SQLite and HTTP redirects."""
    current_theme = session.get('theme', 'dark')
    new_theme = 'light' if current_theme == 'dark' else 'dark'
    session['theme'] = new_theme
    
    profile = get_active_profile()
    if profile:
        conn = get_db_connection()
        conn.execute('UPDATE profiles SET theme = ? WHERE id = ?', (new_theme, profile['id']))
        conn.commit()
        conn.close()
        
    # Redirect back to the referrer or default to dashboard
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/restart', methods=['POST'])
def restart_challenge():
    """Wipes current profile tasks and logs, restarting the setup phase for a new 21-day program."""
    profile = get_active_profile()
    if profile:
        conn = get_db_connection()
        conn.execute('DELETE FROM days_tasks WHERE profile_id = ?', (profile['id'],))
        conn.execute('DELETE FROM profiles WHERE id = ?', (profile['id'],))
        conn.commit()
        conn.close()
        
    session.pop('profile_id', None)
    flash("Your previous challenge has been reset. Let's configure your new growth path!", "success")
    return redirect(url_for('setup'))

@app.route('/export-csv')
def export_csv():
    """Generates and serves a formatted CSV file listing user profile statistics and day-by-day task logs."""
    profile = get_active_profile()
    if not profile:
        return redirect(url_for('setup'))
        
    conn = get_db_connection()
    tasks = conn.execute('SELECT * FROM days_tasks WHERE profile_id = ? ORDER BY day_number ASC', (profile['id'],)).fetchall()
    conn.close()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write meta headers
    writer.writerow(['21-DAY LIFE UPGRADE PLANNER - PROGRESS REPORT'])
    writer.writerow(['User Name', profile['name']])
    writer.writerow(['Growth Domain', profile['domain']])
    writer.writerow(['Current Level', profile['level']])
    writer.writerow(['Daily Focus Time', f"{profile['available_time']} minutes"])
    writer.writerow(['Wake-Up / Sleep Schedule', f"{profile['wake_time']} / {profile['sleep_time']}"])
    writer.writerow(['Current Streak', f"{profile['streak']} days"])
    writer.writerow(['Start Date', profile['start_date']])
    writer.writerow([])
    
    # Write column headers
    writer.writerow([
        'Day Number', 
        'Main Task Description', 'Main Task Completed', 
        'Habit Suggestion', 'Habit Completed', 
        'Lifestyle Upgrade', 'Lifestyle Completed', 
        'Reflection Prompt', 'Reflection Response', 'Reflection Completed',
        'Estimated Time', 'Date Logged'
    ])
    
    # Write logs
    for t in tasks:
        writer.writerow([
            t['day_number'],
            t['main_task'], 'Yes' if t['main_completed'] else 'No',
            t['habit'], 'Yes' if t['habit_completed'] else 'No',
            t['lifestyle'], 'Yes' if t['lifestyle_completed'] else 'No',
            t['reflection_prompt'], t['reflection_response'] or '', 'Yes' if t['reflection_completed'] else 'No',
            t['est_time'], t['date_completed'] or 'Not Logged'
        ])
        
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename={profile['name'].replace(' ', '_')}_21_day_upgrade_report.csv"
    response.headers["Content-type"] = "text/csv; charset=utf-8"
    return response

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
