.PHONY: build update-data test
build:
	python3 -m scripts.build

update-data:
	python3 -m scripts.update_data $(if $(DATE),--date "$(DATE)")

test:
	python3 -m unittest discover -s tests
	node --test tests/search.test.cjs
