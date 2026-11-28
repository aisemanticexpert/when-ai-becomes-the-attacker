# When AI Becomes the Attacker

**Rajesh Kumar Gupta — Solution Architect | 2026–2027 Enterprise Defense Edition**

## Chapter laboratories (initial import)

The 40 Python chapter scripts are in [labs/](labs/). These are offline, educational defensive exercises, not production controls. Install Python 3.11+ and run:

```sh
python -m pip install -r requirements.txt
python labs/ch01.py
```

The full test runner is `python run_labs.py`. Chapters 24 and 26 require the original SDS Turtle ontology at `ontology/sds-aidefense.ttl` (not yet uploaded). The full source archive also includes the Kafka implementation, enterprise workshop, diagrams, and LaTeX manuscript; these are not part of this initial import. Complete the import before running the full suite.

All examples use synthetic data or loopback. See [SECURITY.md](SECURITY.md).

## Nine cover-domain examples (Final Cover Edition)

See [Nine Domains, One Defense Architecture](enterprise/README.md) (book pages 227–230) for the banking, finance, policy, aviation, SAP/ERP, SaaS, cloud, AI agent and nuclear training-document examples. Run `python -m enterprise.cover_domains` and `python -m unittest enterprise.test_cover_domains -v`. The standalone SPARQL query and per-domain evidence inspector are in the same folder. The complete Kafka and ontology source import remains separate.

## Expanded Nine Industry Edition (pages 231–282)

See [Practical Cyber Defense Across Nine Industries](industry/README.md) for nine distinct controls, executable programs, SPARQL queries, a shared SQLite/RDF fixture and optional Kafka replay. Run `python -m industry.workshop` and `python -m unittest industry.test_workshop -v`. The full book and SDS source remain in the downloadable source package.

## First Edition – 2026 update

The [live streaming laboratory](streaming/README.md) is now available, including the Kafka transport, RDF projection, dashboard, evidence investigations and tests. The [enterprise workshop](enterprise/lab.py) adds the multi-domain and artifact integrity checks. Run `python -m streaming.demo local --state demo-local --delay 2` with the pinned requirements installed. The full SDS Turtle file remains in the downloadable source archive: copy it to `ontology/sds-aidefense.ttl` before running full ontology-dependent tests. Kafka and SHACL integration are not production-tested. This repository remains a partial import of the full manuscript archive.
