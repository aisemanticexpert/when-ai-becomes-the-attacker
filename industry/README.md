# Practical Cyber Defense Across Nine Industries

Python 3.11+, RDFLib 7.5.0. Run from the repository root:

```sh
python -m pip install -r requirements.txt
python -m industry.workshop --domain all
python -m industry.workshop --domain nuclear --output nuclear-output
python -m unittest industry.test_workshop -v
```

To load the supplied SDS Turtle slice from the downloadable book source package, append `--sds streaming/sds_slice.ttl` after copying that file into the local checkout. The graph uses SDS class IRIs as proposed control references. The `example.org` classes and properties are educational extensions, not SDS terms. Outputs: events.jsonl, evidence.ttl. The protected fixture is in-memory SQLite; draft, verification, and read operations all dispatch only a harmless local read. The case fields simulate trusted grant and freshness inputs, not authenticated caller-supplied claims. No live system or real AI model is connected.

Domain keys: banking, finance, policy, aviation, erp, saas, cloud, agent, nuclear. Each has its own Python entry point and SPARQL query. All nine have two events: one accepted and one rejected. The nuclear and aviation examples concern fictional training records only.

## Book navigation

Pages 231–282 of the 282-page Nine Industry Edition. Each domain has five pages beginning at 232, 237, 242, 247, 252, 257, 262, 267, and 272 respectively. Shared implementation begins at 277.

## Optional Kafka replay

Install `confluent-kafka`. Use a disposable broker bound to loopback with a pre-created topic `industry.evidence.v1`. Start the consumer in one terminal: `python -m industry.kafka_replay consume industry-ledger.db`. In another terminal run `python -m industry.kafka_replay publish industry-output/events.jsonl`. Stop with Ctrl-C. Inspect `industry-stream.ttl` after each event. Event IDs are fixed for this fixture; repeated identical messages are deduplicated, conflicting IDs stop processing. Use a fresh ledger and consumer group for different fixture versions. Real Kafka broker tests have not been performed. No security decisions depend on Kafka. Production requires authenticated sources, schema validation, isolation, a transactional outbox and scoped retention; see Chapter 30.
