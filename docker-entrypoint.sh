#!/bin/bash

set -e

PROJECT_NAME='referencecloud'
PROJECT_REPO=/code/$PROJECT_NAME

DEFAULT_CMD=runserver

C_RED='\033[0;31m'
C_RESET='\033[0m'

function title () {
    echo -e "${C_RED}*** $* ***${C_RESET}"
}

function _wait_database () {
  # Wait until the database is up and running.
  # REF: https://docs.docker.com/compose/startup-order/

  RETRIES=5
  until psql -U ${POSTGRES_USER} --command='\q'; do
    >&2 echo "Waiting for postgres server: Remaining attempts: $((RETRIES--))"
    if [ $RETRIES -eq 0 ]; then
      echo "Waiting for postgres server: Can't access postgres server. Check database logs for errors."
      exit 1
    fi
    sleep 6
  done
  >&2 echo "Waiting for postgres server: Server is up."
}

function _install_python_deps () {
  title "install-python-deps"
  if [ $1 ]; then
    title "Installing ${1}"
    pip install $1
  else
    title "Installing all packages from requirements/${RC_ENVIRONMENT}.txt"
    pip install -r requirements/$RC_ENVIRONMENT.txt
  fi

}

function _collect_static () {
  title "collect-static"
  python -m manage collectstatic --noinput -i node_modules "$@"
  python -m manage compilemessages
}

if [[ $1 == "" ]]; then
  CMD=$DEFAULT_CMD
else
  CMD=$1
  shift
fi

case $CMD in
  help)
    echo "
    Usage:
      docker-compose run backend <command>

      commands:
        help: This help text.

        manage:
            Executes Django management command. You can add manage sub commands
            such as:
            $ docker-compose run backend manage migrate
            $ docker-compose run backend manage --help

        pip-install:
            Install the application development dependencies. This is required
            to run manage and runserver commands.

        runserver:
            Executes the application (development).

        shell:
            Starts Bash shell.
    "
  ;;

  pip-install)
    _install_python_deps
  ;;

  manage)
    _wait_database
    ./manage.py "$@"
  ;;

  runserver)
      _wait_database
    ./manage.py runserver 0.0.0.0:8000 "$@"
  ;;

  gunicorn)
    exec gunicorn --reload -b 0.0.0.0:8000 referencecloud.wsgi:application
  ;;

  shell)
    exec /bin/bash "$@"
  ;;

  exec)
    exec "$@"
  ;;
esac
