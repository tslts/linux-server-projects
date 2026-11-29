# Linux Server Projects

A hands-on Linux server administration project developed as part of the TVT26KMO coursework. The project covers Linux server management, web applications, database integration, server monitoring, database replication, remote backups, automated testing, and continuous deployment.

**GitHub repository:** [tslts/linux-server-projects](https://github.com/tslts/linux-server-projects)

## Project Overview

The repository is organized into weekly assignments. Each week introduces practical server administration and automation tasks, building towards a tested and automatically deployed web application.

| Week | Topic | Main Technologies |
|---|---|---|
| 2 | Flask application and guestbook | Python, Flask, MariaDB |
| 3 | Server monitoring | Bash, systemd, HTML |
| 4 | Database replication and remote backups | MariaDB, Bash, SSH |
| 5 | Automated testing and deployment | Flask, pytest, Ruff, GitHub Actions, Nginx |

## Week 2 – Flask Guestbook

A Flask web application connected to MariaDB. The application provides a guestbook and a persistent visitor counter.

**Key features**
- Flask-based web application
- MariaDB database integration
- Guestbook functionality
- Persistent visitor counter

**Main files**
- `week2/app.py`
- `week2/database.py`
- `week2/templates/viikko2.html`

## Week 3 – Server Monitoring

A Bash-based monitoring solution that collects server information and generates an HTML report. Automated execution is configured using systemd.

**Key features**
- Server resource monitoring
- HTML status report
- Disk usage thresholds
- Automated execution with a systemd service and timer

**Main files**
- `week3/monitor.sh`
- `week3/timer/monitor.service`
- `week3/timer/monitor.timer`

## Week 4 – Database Replication and Backups

MariaDB primary–replica replication and automated remote backups.

**Key features**
- MariaDB binary logging
- Primary–replica replication
- Replication status and error monitoring
- Timestamped compressed backups
- Remote transfer over SSH
- Backup retention management

Replication was verified with both servers reporting the same visitor counter value. The replica's I/O and SQL threads were running without reported errors.

**Main files**
- `week4/app.py`
- `week4/backup.sh`
- `week4/mariadb.cfg`

**Note:** The tracked Week 4 directory does not currently contain all files referenced by the application, including `database.py` and the HTML template.

## Week 5 – Automated Testing and Deployment

A Flask application deployed behind Nginx and served using Gunicorn. The project includes automated tests, code quality checks, and a GitHub Actions deployment pipeline.

**Key features**
- Flask application with database integration
- Gunicorn application server
- Nginx reverse proxy
- Automated tests with pytest
- Code quality checks with Ruff
- GitHub Actions CI/CD workflow
- SSH-based deployment
- Health checks and deployment rollback handling

**Testing results**
- 8 tests passed
- Ruff checks passed

**Main files and directories**
- `week5/app.py`
- `week5/db.py`
- `week5/requirements.txt`
- `week5/requirements-dev.txt`
- `week5/tests/`
- `week5/deploy/`
- `.github/workflows/ci-cd.yml`

## Shared Resources

Shared CSS resources are stored in the `shared/` directory.

- `shared/style.css`
- `shared/static/styles.css`

## Technologies

| Category | Technologies |
|---|---|
| Operating system | AlmaLinux |
| Programming | Python, Bash |
| Web framework | Flask |
| Application server | Gunicorn |
| Web server | Nginx |
| Database | MariaDB |
| Database driver | PyMySQL |
| Automation | systemd, Bash |
| Testing | pytest |
| Code quality | Ruff |
| CI/CD | GitHub Actions |
| Remote administration | SSH |
| Version control | Git |

## Repository Structure

```text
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
```

## Security Practices

The project uses several security-oriented practices:

- SSH-based remote administration and deployment
- GitHub Actions secrets for deployment credentials
- Restricted deployment permissions
- Environment-based application configuration
- Automated deployment health checks
- Backup creation and rollback handling

**Important:** Credentials, passwords, private keys, and environment files containing secrets should not be committed to the repository.

## Project Status

The repository documents practical Linux server administration tasks, from web application development and monitoring to database replication and automated deployment.
