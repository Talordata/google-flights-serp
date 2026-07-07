.PHONY: install
install:
	python -m pip install poetry==1.8.2
	poetry install

.PHONY: test
test:
	poetry run pytest

.PHONY: serp
serp:
	@if [ -z "$(DEPARTURE_ID)" ] || [ -z "$(ARRIVAL_ID)" ] || [ -z "$(OUTBOUND_DATE)" ]; then \
		echo "Error: DEPARTURE_ID, ARRIVAL_ID, and OUTBOUND_DATE are required."; \
		exit 1; \
	else \
		poetry run talordata-google-flights-serp --departure-id="$(DEPARTURE_ID)" --arrival-id="$(ARRIVAL_ID)" --outbound-date="$(OUTBOUND_DATE)" --output=flights.json; \
	fi
