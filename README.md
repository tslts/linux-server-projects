Linux Server Projects

A hands-on Linux server administration project developed as part of the TVT26KMO coursework. The project covers Linux server management, web applications, database integration, server monitoring, database replication, remote backups, automated testing, and continuous deployment.

GitHub repository: tslts/linux-server-projects

Project overview

The repository is organized into weekly assignments. Each week introduces practical server administration and automation tasks, building towards a tested and automatically deployed web application.

Week

Topic

Main technologies

2

Flask application and guestbook

Python, Flask, MariaDB

3

Server monitoring

Bash, systemd, HTML

4

Database replication and remote backups

MariaDB, Bash, SSH

5

Automated testing and deployment

Flask, pytest, Ruff, GitHub Actions, Nginx

Week 2 — Flask and MariaDB

Directory: week2/

Week 2 introduces a Flask web application connected to a MariaDB database.

Features

Visitor counter stored in the database.

Guestbook for submitting names and messages.

Persistent storage of guestbook entries.

Database connection configured through environment variables.

HTML rendering using a Jinja template.

Input validation for guestbook submissions.

Main files

app.py — Flask routes, request handling, and application logic.

database.py — MariaDB connection setup.

templates/viikko2.html — Web interface.

The application reads and updates the visitor counter and retrieves stored guestbook messages. New messages are inserted using parameterized SQL queries.

The application is designed to run behind a web server and an application server such as Nginx and Gunicorn.

Week 3 — Server monitoring

Directory: week3/

Week 3 introduces automated server monitoring using a Bash script and systemd timers.

The script collects basic system information and generates an HTML report that can be viewed in a browser.

Monitored information

Report generation time and time zone.

Server uptime.

Root filesystem disk usage.

Total memory.

Available memory.

Disk usage status.

Disk usage thresholds

Disk usage

Status

Below 80%

OK

80% to below 90%

WARNING

90% or above

CRITICAL

Automation

The systemd timer schedules the monitoring service to run after boot and then approximately every 30 seconds.

The script creates a temporary HTML file before replacing the previous report. It also creates a backup of the existing report when one is present.

Main files

monitor.sh — Collects system information and generates the HTML report.

timer/monitor.service — Defines the monitoring task.

timer/monitor.timer — Schedules recurring execution.

This assignment demonstrates Bash variables, command substitution, pipelines, text processing with awk, conditional logic, file handling, and systemd automation.

Week 4 — MariaDB replication and remote backups

Directory: week4/

Week 4 extends the project to two virtual servers using MariaDB primary–replica replication (master–slave replication).

The purpose is to replicate the visitor counter between the two servers and verify that the replica receives database changes from the primary server.

Database replication

The MariaDB configuration includes:

A unique server_id for each database server.

Binary logging enabled on the primary server.

Row-based binary logging using binlog_format = ROW.

Binary log retention configured for seven days.

Replication restricted to the visitordb.visits table.

Verification

The replication status was checked on the replica server. At the time of verification:

The replication I/O thread was running.

The replication SQL thread was running.

No I/O or SQL replication errors were reported.

The reported replication delay was zero seconds.

The visitor counter value was 403 on both servers.

These results confirm that replication was healthy and both servers had the same counter value at the time of the check.

Remote backups

The backup.sh script creates timestamped compressed tar archives of HTML files and transfers them to a remote host over SSH.

The script also:

Logs successful and failed backup attempts.

Uses a temporary destination filename before finalizing an archive.

Attempts to retain the two newest backup archives.

Main files

app.py — Flask route for displaying the visitor counter.

mariadb.cfg — MariaDB server and binary logging configuration.

backup.sh — Remote backup and retention script.

Note: The repository currently tracks only these three Week 4 files. The deployed application also depends on supporting files, including a database connection module and an HTML template, which are not included in the tracked Week 4 directory.

Week 5 — Testing and automated deployment

Directory: week5/

Week 5 brings the project together with automated testing, code quality checks, and a CI/CD pipeline that deploys the application to a Linux server.

Application

The Flask application uses Gunicorn as its application server and PyMySQL for database access. Nginx acts as a reverse proxy.

The application includes a health endpoint that reports application status and deployed commit information.

Automated testing and code quality

The project uses:

pytest for automated tests.

Ruff for Python linting.

GitHub Actions for continuous integration and deployment.

The recorded verification results include eight passing tests and successful Ruff checks.

Continuous integration and deployment

The workflow is defined in .github/workflows/ci-cd.yml.

The pipeline runs tests and code quality checks. Deployment is configured to run after the checks succeed for a push to the main branch.

The deployment process uses SSH and GitHub Actions secrets to authenticate to the server. Server-side deployment logic installs the application, manages service configuration, checks Nginx configuration, restarts the application service, and verifies the deployed health endpoint.

Deployment and service configuration

The repository contains:

deploy/nginx/viikko5.conf — Nginx reverse proxy configuration.

deploy/systemd/viikko5.service — systemd service definition.

deploy/sql/schema.sql — Database schema.

scripts/deploy.sh — Deployment script.

tests/test_app.py — Automated tests.

requirements.txt — Runtime Python dependencies.

requirements-dev.txt — Development and testing dependencies.

static/app.js — Browser-side JavaScript.

templates/index.html — Web interface.

app.py — Flask application.

db.py — Database integration.

The deployment setup also includes server-side validation of approved service and Nginx configurations, health checks, and rollback handling.

Shared resources

Directory: shared/

Contains shared CSS styles used by the project's web interfaces.

Files:

style.css

static/styles.css

The styles define the visual layout, colors, typography, forms, and other shared interface components.

Technologies

Area

Technologies

Operating system

Linux, AlmaLinux

Backend

Python, Flask, Gunicorn

Database

MariaDB, PyMySQL

Frontend

HTML, CSS, JavaScript

Web server

Nginx

Automation

Bash, systemd services and timers

Database replication

MariaDB binary logging and replication

Backups

tar, SSH

Version control

Git, GitHub

CI/CD

GitHub Actions

Testing

pytest

Code quality

Ruff

Repository structure

linux-server-projects/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── shared/
│   ├── static/
│   │   └── styles.css
│   └── style.css
├── week2/
│   ├── app.py
│   ├── database.py
│   └── templates/
│       └── viikko2.html
├── week3/
│   ├── monitor.sh
│   └── timer/
│       ├── monitor.service
│       └── monitor.timer
├── week4/
│   ├── app.py
│   ├── backup.sh
│   └── mariadb.cfg
├── week5/
│   ├── app.py
│   ├── db.py
│   ├── deploy/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── scripts/
│   ├── static/
│   ├── templates/
│   └── tests/
└── .gitignore

Security considerations

Do not commit passwords, database credentials, private SSH keys, or other secrets to Git.

Use environment variables or protected server-side configuration for sensitive settings.

Restrict SSH access and deployment permissions.

Validate service and web server configuration changes before applying them.

Protect backup archives and review retention policies.

Use appropriate file permissions and service accounts for production applications.

Project status

The repository contains the weekly assignments and the Week 5 CI/CD implementation. Week 4 database replication was verified on the two virtual servers, with both servers reporting the same visitor counter value at the time of verification.

The Week 5 automated tests, code quality checks, and deployment pipeline have been run successfully.

This repository documents practical learning in Linux administration, web application hosting, database management, automation, and deployment.
