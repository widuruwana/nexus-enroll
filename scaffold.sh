#!/bin/bash
# Run this from inside the root of your cloned nexusenroll repo.
# Creates the full folder structure with placeholder files so git tracks empty folders.

set -e

# Root files
touch README.md .gitignore requirements.txt

# Backend
mkdir -p backend/shared
mkdir -p backend/modules
touch backend/main.py backend/requirements.txt
touch backend/shared/__init__.py backend/shared/events.py backend/shared/database.py backend/shared/exceptions.py
touch backend/modules/__init__.py

# Backend modules
for module in user course enrolment grading notification; do
  mkdir -p backend/modules/$module/tests
  touch backend/modules/$module/__init__.py
  touch backend/modules/$module/router.py
  touch backend/modules/$module/models.py
  touch backend/modules/$module/logic.py
  touch backend/modules/$module/repository.py
  touch backend/modules/$module/tests/__init__.py
  touch backend/modules/$module/tests/test_$module.py
done

# Module specific extra files
touch backend/modules/user/factory.py
touch backend/modules/course/reporting.py
touch backend/modules/course/change_requests.py
touch backend/modules/enrolment/strategies.py
touch backend/modules/grading/states.py
touch backend/modules/notification/observers.py

# Frontend
mkdir -p frontend/css frontend/js
touch frontend/index.html
touch frontend/css/style.css
touch frontend/js/api.js frontend/js/student.js frontend/js/faculty.js frontend/js/admin.js

# Docs
mkdir -p docs/uml
touch docs/module-interfaces.md docs/report.md
touch docs/architecture-diagram.png
touch docs/uml/class-diagram.png docs/uml/sequence-enrol.png docs/uml/activity-validation.png docs/uml/state-grade.png

# Scripts
mkdir -p scripts
touch scripts/demo_scenarios.py

echo "NexusEnroll skeleton created."
