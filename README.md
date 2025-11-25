# Smart Task Analyzer

A Django-based web application that intelligently scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Detailed Setup Instructions](#detailed-setup-instructions)
- [Project Structure](#project-structure)
- [How to Run the Project](#how-to-run-the-project)
- [Using the Application](#using-the-application)
- [API Endpoints](#api-endpoints)
- [Algorithm Explanation](#algorithm-explanation)
- [Design Decisions](#design-decisions)
- [Time Breakdown](#time-breakdown)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Future Improvements](#future-improvements)
- [Bonus Challenges](#bonus-challenges)

## Features

### Backend (Django)
- **Intelligent Priority Algorithm**: Calculates task priority using multiple weighted factors
- **Circular Dependency Detection**: Automatically detects and prevents circular dependencies
- **Multiple Sorting Strategies**: 
  - Smart Balance (default): Balances all factors
  - Fastest Wins: Prioritizes low-effort tasks
  - High Impact: Prioritizes importance
  - Deadline Driven: Prioritizes urgency
- **Robust Error Handling**: Validates all inputs and handles edge cases
- **RESTful API**: Clean API endpoints for task analysis

### Frontend (HTML/CSS/JavaScript)
- **Task Input**: Form to add individual tasks and bulk JSON import
- **Analysis Results**: Sorted tasks with priority scores and visual indicators
- **Top 3 Suggestions**: Get personalized recommendations with explanations
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Form Validation**: Client-side validation before API calls

## Quick Start

### 3-Step Setup

1. **Install dependencies**
   ```bash
   cd task_analyzer
   pip install -r requirements.txt
   ```

2. **Run migrations**
   ```bash
   python manage.py migrate
   ```

3. **Start server**
   ```bash
   python manage.py runserver
   ```

4. **Open browser**: Navigate to `http://localhost:8000`

## Detailed Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Installation

1. **Navigate to the project directory**
   ```bash
   cd task_analyzer
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   This installs:
   - Django 4.2.7
   - django-cors-headers 4.3.1

4. **Run database migrations** (creates SQLite database)
   ```bash
   python manage.py migrate
   ```
   
   This creates the `db.sqlite3` file in the project root.

5. **Start the Django development server**
   ```bash
   python manage.py runserver
   ```
   
   You should see:
   ```
   Starting development server at http://127.0.0.1:8000/
   Quit the server with CTRL-BREAK.
   ```

6. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - The API endpoints are available at: `http://localhost:8000/api/`

## Project Structure

```
task_analyzer/
├── manage.py                 # Django management script
├── scoring.py                # Core priority scoring algorithm
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── db.sqlite3                # SQLite database (created after migrate)
│
├── frontend/                 # Frontend static files
│   ├── index.html           # Main HTML page (Django template)
│   ├── styles.css           # CSS styling
│   └── script.js            # JavaScript logic
│
├── task_analyzer/            # Django project package
│   ├── __init__.py
│   ├── settings.py          # Django settings (database, apps, middleware)
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration for deployment
│
└── tasks/                    # Tasks Django app (main application)
    ├── __init__.py
    ├── apps.py              # Django app configuration
    ├── models.py            # Data models (currently empty - stateless API)
    ├── serializers.py       # Task serialization and validation logic
    ├── views.py             # API view functions
    ├── urls.py              # API URL routing
    └── tests.py             # Unit tests for scoring algorithm
```

### Key Files Explained

| File/Folder | Purpose | Main Files |
|-------------|---------|------------|
| `tasks/` | **Main Django app** - Core functionality | `views.py`, `serializers.py`, `urls.py`, `tests.py` |
| `task_analyzer/` | Django project configuration | `settings.py`, `urls.py` |
| `frontend/` | User interface files | `index.html`, `script.js`, `styles.css` |
| `scoring.py` | Priority algorithm implementation | Core scoring functions |

## How to Run the Project

### Starting the Development Server

1. **Make sure you're in the project directory**
   ```bash
   cd task_analyzer
   ```

2. **Start the server**
   ```bash
   python manage.py runserver
   ```

3. **Access the application**
   - Web interface: `http://localhost:8000`
   - API base: `http://localhost:8000/api/`

### Running on a Different Port

If port 8000 is already in use:
```bash
python manage.py runserver 8080
```
Then access at: `http://localhost:8080`

### Quick Commands Reference

| Command | Purpose |
|---------|---------|
| `python manage.py runserver` | Start development server |
| `python manage.py migrate` | Run database migrations |
| `python manage.py test tasks.tests` | Run unit tests |
| `python manage.py createsuperuser` | Create admin user (optional) |

## Using the Application

### Adding Tasks

**Single Task:**
1. Fill in the task form with:
   - Title (required)
   - Due Date (required) - format: YYYY-MM-DD
   - Estimated Hours (required) - positive number
   - Importance rating 1-10 (required)
   - Dependencies (optional) - comma-separated task titles or IDs
2. Click "Add Task"

**Bulk Import:**
1. Paste a JSON array of tasks in the bulk input field:
   ```json
   [
     {
       "title": "Fix login bug",
       "due_date": "2025-11-30",
       "estimated_hours": 3,
       "importance": 8,
       "dependencies": []
     },
     {
       "title": "Write documentation",
       "due_date": "2025-12-05",
       "estimated_hours": 5,
       "importance": 6,
       "dependencies": ["Fix login bug"]
     }
   ]
   ```
2. Click "Import Tasks"

### Analyzing Tasks

1. **Select a Strategy** from the dropdown:
   - **Smart Balance**: Considers all factors (urgency, importance, effort, dependencies)
   - **Fastest Wins**: Prioritizes tasks with low estimated hours
   - **High Impact**: Prioritizes tasks with high importance ratings
   - **Deadline Driven**: Prioritizes tasks based on due date urgency

2. **Click "Analyze Tasks"** to see all tasks sorted by priority score

3. **Click "Get Top 3 Suggestions"** to see personalized recommendations

### Understanding Results

- **Priority Score**: A value between 0 and 1 (higher = more urgent)
- **Priority Label**: High (≥0.7), Medium (0.4-0.7), Low (<0.4)
- **Explanation**: Brief explanation of why the task received its score
- **Color Coding**: Visual indicators (red=High, yellow=Medium, green=Low)

## API Endpoints

### POST `/api/tasks/analyze/`
Analyzes and sorts tasks by priority score.

**Request Body:**
```json
{
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }
  ],
  "strategy": "smart_balance"
}
```

**Response:**
```json
{
  "tasks": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 0.75,
      "priority_label": "High",
      "explanation": "High urgency | High importance"
    }
  ],
  "strategy": "smart_balance",
  "total_tasks": 1
}
```

### POST `/api/tasks/suggest/`
Returns the top 3 task suggestions.

**Request Body:** Same as `/api/tasks/analyze/`

**Response:**
```json
{
  "suggestions": [
    {
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 0.75,
      "priority_label": "High",
      "explanation": "High urgency | High importance"
    }
  ],
  "strategy": "smart_balance",
  "total_analyzed": 5
}
```

### GET `/api/health/`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

### API Testing with curl

**Analyze Tasks:**
```bash
curl -X POST http://localhost:8000/api/tasks/analyze/ \
  -H "Content-Type: application/json" \
  -d '{"tasks": [{"title": "Test", "due_date": "2025-12-31", "estimated_hours": 2, "importance": 8, "dependencies": []}], "strategy": "smart_balance"}'
```

**Health Check:**
```bash
curl http://localhost:8000/api/health/
```

## Algorithm Explanation

The priority scoring algorithm is the core of this application. It intelligently combines multiple factors to determine which tasks should be prioritized. Here's how it works:

### Smart Balance Strategy (Default)

The default algorithm uses a weighted combination of four key factors:

**1. Urgency (35% weight)**
Urgency is calculated based on the proximity of the due date. The algorithm uses a time-decay function that assigns higher scores to tasks with approaching deadlines:
- **Past-due tasks**: Receive scores of 0.95+ with exponential increases for each day overdue. This ensures overdue tasks are always prioritized.
- **Due today**: Score of 0.9
- **Due tomorrow**: Score of 0.8
- **Due in 2-3 days**: Score of 0.7
- **Due in a week**: Score of 0.5
- **Due in 2 weeks**: Score of 0.3
- **More than 2 weeks away**: Scores decrease linearly from 0.3 to 0.1

This approach recognizes that time-sensitive tasks require immediate attention, while still considering other factors.

**2. Importance (30% weight)**
Importance is normalized from the user-provided 1-10 scale to a 0-1 score using the formula: `(importance - 1) / 9`. This ensures that user-defined priorities are respected while maintaining consistency with other factors.

**3. Effort (15% weight)**
Effort uses an inverse relationship - lower effort tasks receive higher scores, promoting "quick wins" that can boost productivity:
- **≤1 hour**: Score of 1.0
- **≤2 hours**: Score of 0.8
- **≤4 hours**: Score of 0.6
- **≤8 hours**: Score of 0.4
- **>8 hours**: Scores decrease from 0.4 to 0.1

This factor helps users tackle smaller tasks that might be blocking progress or provide momentum.

**4. Dependencies (20% weight)**
Tasks that block other tasks receive higher scores, recognizing that completing blocking tasks unlocks progress on multiple fronts:
- **0 blocking tasks**: Score of 0.0
- **1 blocking task**: Score of 0.5
- **2 blocking tasks**: Score of 0.7
- **3+ blocking tasks**: Score of 0.7-1.0 (increases with count)

The final score is calculated as: `(urgency × 0.35) + (importance × 0.30) + (effort × 0.15) + (dependencies × 0.20)`, clamped between 0 and 1.

### Alternative Strategies

The algorithm also supports three specialized strategies that focus on single factors:
- **Fastest Wins**: Uses only effort scores, prioritizing quick tasks
- **High Impact**: Uses only importance scores, prioritizing critical tasks
- **Deadline Driven**: Uses only urgency scores, prioritizing time-sensitive tasks

### Edge Cases Handled

The algorithm includes robust handling for:
- **Past-due tasks**: Exponential scoring ensures they're always high priority
- **Invalid data**: Comprehensive validation with clear error messages
- **Circular dependencies**: Detection algorithm prevents infinite loops
- **Missing dependencies**: Gracefully handles tasks with no dependencies
- **Extreme values**: Scores are clamped to valid ranges

## Design Decisions

### 1. Stateless API Design
**Decision**: Tasks are not persisted to the database; they're processed in-memory per request.

**Rationale**: 
- Simplifies the implementation for this assignment
- Allows users to experiment with different task sets without database clutter
- Reduces complexity while maintaining functionality

**Trade-off**: Tasks are lost between sessions. For production, we'd add persistence.

### 2. Modular Scoring Algorithm
**Decision**: Separated scoring logic into a standalone `scoring.py` module.

**Rationale**:
- Makes the algorithm easily testable
- Allows reuse across different parts of the application
- Simplifies maintenance and future enhancements

**Trade-off**: Requires careful path management for imports, but improves code organization.

### 3. Weighted Combination vs. Rule-Based System
**Decision**: Used weighted combination of factors rather than strict priority rules.

**Rationale**:
- More flexible and nuanced than "if-else" chains
- Allows fine-tuning through weight adjustments
- Better handles cases where factors conflict

**Trade-off**: Requires careful weight calibration, but provides more intelligent prioritization.

### 4. Multiple Strategy Support
**Decision**: Implemented four different sorting strategies instead of just one.

**Rationale**:
- Different users have different prioritization preferences
- Allows experimentation to find what works best
- Demonstrates algorithm flexibility

**Trade-off**: Adds complexity, but significantly improves usability.

### 5. Frontend-Backend Separation
**Decision**: Kept frontend as static files served via Django templates.

**Rationale**:
- Simpler deployment
- Easier to modify frontend independently
- Can be served via CDN in production

**Trade-off**: Less Django integration, but more flexible architecture.

### 6. Circular Dependency Detection
**Decision**: Implemented graph-based cycle detection algorithm.

**Rationale**:
- Prevents infinite loops in dependency resolution
- Provides clear error messages to users
- Essential for data integrity

**Trade-off**: Adds computational overhead, but critical for correctness.

## Time Breakdown

Approximate time spent on each section:

- **Project Setup & Structure**: 30 minutes
  - Setting up Django project structure
  - Creating directory organization
  - Configuring settings and URLs

- **Algorithm Design & Implementation**: 2 hours
  - Designing the scoring formula
  - Implementing urgency, importance, effort, and dependency calculations
  - Testing edge cases and fine-tuning weights

- **Backend Development**: 2.5 hours
  - Converting Flask code to Django
  - Creating views, serializers, and URL routing
  - Implementing validation and error handling
  - Circular dependency detection

- **Frontend Development**: 2 hours
  - Creating HTML structure and forms
  - Implementing CSS styling and responsive design
  - Writing JavaScript for API communication
  - Adding form validation and error handling

- **Testing**: 1.5 hours
  - Writing comprehensive unit tests
  - Testing all scoring functions
  - Testing edge cases and validation

- **Documentation**: 1 hour
  - Writing README with all required sections
  - Documenting API endpoints
  - Explaining algorithm and design decisions

- **Debugging & Refinement**: 1 hour
  - Fixing import paths
  - Testing end-to-end functionality
  - Refining user experience

**Total**: ~10.5 hours

## Testing

The project includes comprehensive unit tests for the scoring algorithm.

### Running Tests

```bash
python manage.py test tasks.tests
```

### Test Coverage

The test suite includes:
- **Urgency Score Tests**: Past-due, due today, far future scenarios
- **Importance Score Tests**: Min, max, and mid-range values
- **Effort Score Tests**: Low, medium, and high effort scenarios
- **Dependency Score Tests**: Tasks with and without dependencies
- **Priority Score Tests**: All four strategies
- **Circular Dependency Tests**: Detection and prevention
- **Validation Tests**: Valid and invalid task data

**Total**: 8 test classes with 20+ individual test cases

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'django'"
**Solution:** Make sure you've installed dependencies:
```bash
pip install -r requirements.txt
```

### Issue: "Port 8000 already in use"
**Solution:** Use a different port:
```bash
python manage.py runserver 8080
```
Then access at: `http://localhost:8080`

### Issue: "No such file or directory: manage.py"
**Solution:** Make sure you're in the `task_analyzer` directory:
```bash
cd task_analyzer
python manage.py runserver
```

### Issue: Frontend not loading (CSS/JS not working)
**Solution:** The frontend uses Django's static file system. Make sure:
1. You're running the server: `python manage.py runserver`
2. The `frontend/` directory contains `index.html`, `styles.css`, and `script.js`
3. Django settings have `STATICFILES_DIRS` configured (already set in `settings.py`)

### Issue: "Circular dependency detected"
**Solution:** This is a feature, not a bug. Check your task dependencies - you have a circular reference (e.g., Task A depends on Task B, and Task B depends on Task A). Remove the circular dependency.

### Issue: Database errors
**Solution:** Run migrations:
```bash
python manage.py migrate
```

## Future Improvements

Given more time, I would implement:

### 1. Database Persistence
- Add Django models to store tasks
- Implement user authentication
- Allow saving and loading task sets
- Track task completion history

### 2. Dependency Graph Visualization
- Visual representation of task dependencies
- Interactive graph showing blocking relationships
- Highlight circular dependencies visually

### 3. Advanced Algorithm Features
- **Learning System**: Track which suggested tasks users actually complete and adjust weights
- **Date Intelligence**: Consider weekends and holidays in urgency calculations
- **Context Awareness**: Factor in user's current workload and available time
- **Custom Weight Configuration**: Allow users to adjust algorithm weights

### 4. Enhanced Frontend
- **Eisenhower Matrix View**: 2D grid showing Urgent vs Important tasks
- **Drag-and-drop Task Management**: Reorder tasks visually
- **Task Templates**: Pre-defined task sets for common scenarios
- **Export/Import**: Save task sets as JSON files

### 5. Performance Optimizations
- Caching for frequently analyzed task sets
- Batch processing for large task lists
- Background job processing for complex analyses

### 6. Additional Features
- **Task Categories/Tags**: Group related tasks
- **Time Tracking**: Track actual vs estimated hours
- **Notifications**: Reminders for upcoming deadlines
- **Collaboration**: Share task lists with team members

### 7. Production Readiness
- Comprehensive error logging
- API rate limiting
- Input sanitization and security hardening
- Docker containerization
- CI/CD pipeline setup

## Bonus Challenges

While the core assignment is complete, the following bonus features could be added:

- ✅ **Unit Tests**: Comprehensive test suite implemented (8 test classes, 20+ tests)
- ⏳ **Dependency Graph Visualization**: Not implemented (estimated 30-45 min)
- ⏳ **Date Intelligence**: Not implemented (estimated 30 min)
- ⏳ **Eisenhower Matrix View**: Not implemented (estimated 45 min)
- ⏳ **Learning System**: Not implemented (estimated 1 hour)

## License

This project is open source and available for educational purposes.

## Author

Developed as a submission for the Smart Task Analyzer assignment.
