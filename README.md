# ReferenceCloudBackend

## Requirements:
Runs on **Python3.10**
**Docker version 20.10.12, build e91ed57**
**docker-compose version 1.29.2, build 5becea4c**

## Dev setup:
**Running via  terminal**
1. Create virtualenvironment
2. Ensure you're in the same directory as [manage.py](manage.py).
3. Run `cp .env.example .env`, and populate necessary values
4. Install requirements `pip install -r requirements/dev.txt`
5. Install postgresql, and ensure db is up and running at port 5432
6. Update `.env` file according to DB host and port; if you don't want to use postgres, use sqlite.
7. Run migrations `./manage.py migrate --settings="referencecloud.settings.dev`
8. Access site at [http://localhost:8000/](http://localhost:8000/)
9. In order to create superuser use `./manage.py createsuperuser --settings="referencecloud.settings.dev`


**Dev Setup, running via docker-compose**
1. Ensure you have docker running and `docker-compose` installed
2. Ensure you're in the same directory as [manage.py](manage.py).
3. Run `cp .env.example .env`, and populate necessary values
4. Run `docker-compose up`
5. Open a new terminal and run `docker-compose run backend manage migrate`
6. Access site at [http://localhost:8000/](http://localhost:8000/)
7. In order to create superuser use `docker-compose run backend manage createsuperuser`


**Docker hub Instructions**
1. `docker login`
2. In case you'd like to pull the docker image from docker hub use `docker pull referencecloud/rc-server:latest`


**Authorization**
1. Once the frontend has the `key` from the `login/auth0` API then each request needs to send the following header:
```
Authorization: Token <the value of key>
```


## Changing Environments
- This project uses [python decouple](https://pypi.org/project/python-decouple/) for reading values from environment.
- The environment variable `RC_ENVIRONMENT` can be used to change different environments.
  - The available values are `dev`, `staging`, `production`, `tests`; defaulted to `dev`


## API Docs
- We use [drf-yasg](https://pypi.org/project/drf-yasg/) to automagically generate documentation for our API endpoints
- The swagger documentation is only available in the dev environment at [localhost:8000/docs/](http://localhost:8000/docs/)

## Deployment
- We deploy `uwsgi` as the application server running behind `nginx`
- `uwsgi` is handled using `supervisor`
- The respective configuration files are in [uwsgi](referencecloud/uwsgi), [supervisor](referencecloud/supervisor) and [nginx](referencecloud/nginx) directories.
- In order to deploy the backend follow the below steps:
  - Login to the server on Digital Ocean (ask for file from Daniel)
  - ```ssh -i ~/.ssh/referenceCloud/privateKey david@dev1.referencecloud.com```
  - You'll land on ```david@dev1:~```
  - cd to the project directory `cd source/ReferenceCloudBackend/`
  - Checkout the branch that you want to deploy or pull master
  - In order to deploy run:
    - ```sudo supervisorctl restart```
    - Output
    ```
        david@dev1:~/source/ReferenceCloudBackend$ sudo supervisorctl restart all
        [sudo] password for david:
        staging_backend                  RUNNING   pid 1032434, uptime 6 days, 0:29:21
      ```
  - In case there are any migrations that you want to run then use (in the project directory) and virtualenvironment activated
    - `source /home/david/environments/rc_env_staging/bin/activate`
  - `./manage.py migrate --settings="referencecloud.settings.staging"`
  - In order to see all the migrations use
  - `./manage.py showmigrations --settings="referencecloud.settings.staging"`
  - In order to view the errors on the uwsgi server, cd to project directory and tail the err file
    - `tail -n 10 uwsgi.err.log`
  - In order to create a superuser for the application use:
    - `./manage.py createsuperuser --settings="referencecloud.settings.staging"`
