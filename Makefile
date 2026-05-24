.PHONY: install run migrate makemigrations shell superuser test freeze clean

install:
	pip install --upgrade pip
	pip install -r requirements.txt

run:
	python manage.py runserver

pbrun:
	python manage.py runserver 0.0.0.0:8000

makemigrations:
	python manage.py makemigrations

migrate:
	python manage.py migrate

shell:
	python manage.py shell

superuser:
	python manage.py createsuperuser

test:
	python manage.py test

freeze:
	pip freeze > requirements.lock.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete