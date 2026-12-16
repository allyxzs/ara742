.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara742 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara742 demo

grafico:
	./bin/ara742 grafico assets/grafico.svg

serve:
	./bin/ara742 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara742 grafico /tmp/ara742-grafico-check.svg
	diff assets/grafico.svg /tmp/ara742-grafico-check.svg
	./bin/ara742 demo > /dev/null
	./bin/ara742 escanear exemplo/config-exemplo.env > /dev/null || test $$? -eq 2

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
