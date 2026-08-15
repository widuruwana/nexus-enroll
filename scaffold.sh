#!/bin/bash
# Run this from inside the root of your cloned nexusenroll repo.
# Creates the full folder structure with placeholder files so git tracks empty folders.

set -e

# Root files
touch .gitignore requirements.txt

# Backend shared
mkdir -p backend/shared
touch backend/main.py backend/requirements.txt
touch backend/shared/__init__.py
touch backend/shared/entities.py
touch backend/shared/events.py
touch backend/shared/database.py
touch backend/shared/exceptions.py

# Backend modules init
mkdir -p backend/modules
touch backend/modules/__init__.py

# Domain modules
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

# Facade modules
for facade in student faculty admin; do
  mkdir -p backend/modules/$facade
  touch backend/modules/$facade/__init__.py
  touch backend/modules/$facade/facade.py
  touch backend/modules/$facade/router.py
done

# Frontend
mkdir -p frontend/css frontend/js
touch frontend/index.html
touch frontend/css/style.css
touch frontend/js/api.js
touch frontend/js/student.js
touch frontend/js/faculty.js
touch frontend/js/admin.js

# Docs
mkdir -p docs/uml
touch docs/module-interfaces.md
touch docs/report.md
touch docs/architecture-diagram.png
touch docs/uml/class-diagram.png
touch docs/uml/sequence-enrol.png
touch docs/uml/activity-validation.png
touch docs/uml/state-grade.png

# Scripts
mkdir -p scripts
touch scripts/demo_scenarios.py

echo "NexusEnroll skeleton created."
