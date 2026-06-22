.PHONY: install pipeline quality features ml site all

install:
	pip install -r requirements.txt

pipeline:
	python -m src.pipeline --source sample

quality:
	python -m src.data_quality

features:
	python -m src.features

ml:
	python -m src.ml_model

site:
	python -m src.export_site_data

all: pipeline features quality ml site
