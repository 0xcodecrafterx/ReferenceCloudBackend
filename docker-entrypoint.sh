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

function _install_python_deps () {
  title "install-python-deps"
  # if no arguments supplied, install all requirements
  if [ "$#" -eq  "0" ]; then
    title "Installing all packages from requirements/${RC_ENVIRONMENT}.txt"
    pip install -r requirements/$RC_ENVIRONMENT.txt
  else
    title "Installing ${@}"
    pip install $@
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
    _install_python_deps "$@"
  ;;

  manage)
    ./manage.py "$@"
  ;;

  runserver)
    _install_python_deps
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
