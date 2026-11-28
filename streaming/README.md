# Live semantic defense lab

Local synthetic example from the book: scoped SQLite reads, durable evidence ledger, RDF graph, SPARQL correlation and optional Kafka transport. Network observations are simulated. This is not a production security gateway or IDS. Never expose the loopback dashboard or connect to production assets.

Install the repository requirements, then run:

```sh
python -m streaming.demo local --state demo-local --delay 2
```

In a separate terminal, use `python -m streaming.demo serve --state demo-local` and open http://127.0.0.1:8765. Expected event counts: 4, 7, 8, 8, 11. Correlation counts 0, 0, 1, 1, 2 assume the events fall within the 60-second window. These are investigation candidates, not confirmed intrusions.

For optional Kafka transport, install `streaming/requirements-kafka.txt` and configure a disposable loopback-only broker with topic `defense.events.v1`. Run the demo's consume, relay, serve and generate modes in separate terminals with a new state directory and consumer group. Real broker integration remains untested. The durable ledger deduplicates event IDs; it does not guarantee distributed exactly-once semantics.

The full SDS ontology, additional examples and original detailed instructions remain in the complete downloadable source package. The runtime uses the supplied SDS assertion slice. The ontology mapping test requires `ontology/sds-aidefense.ttl` from the package.
