# syntax=docker/dockerfile:1
# Base stage
# Add runtime dependencies here.
FROM python:3.10.1-bullseye as base

LABEL authors="Dhruv Singh <dhruvsingh.er@gmail.com>"

ARG RC_ENVIRONMENT
ENV RC_ENVIRONMENT=${RC_ENVIRONMENT}

ARG DJANGO_SETTINGS_MODULE
ENV DJANGO_SETTINGS_MODULE=${DJANGO_SETTINGS_MODULE}

ARG DATABASE_URL
ENV DATABASE_URL=${DATABASE_URL}

# Set the stdout/stderr streams in Python to be unbuffered
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# use updated pip
RUN pip install --no-cache-dir --upgrade pip

WORKDIR /code

COPY . /code/

# Dev stage
# Contains base + dev dependencies. Used for local development
FROM base AS dev
RUN pip install -r requirements/${RC_ENVIRONMENT}.txt

ENTRYPOINT ["/code/docker-entrypoint.sh"]
