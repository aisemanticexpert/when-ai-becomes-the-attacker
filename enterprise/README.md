# Nine Domains, One Defense Architecture

Companion code for pages 227–230 of the 230-page Final Cover Edition of *When AI Becomes the Attacker*. `cover_domains.py` matches the numbered listing on page 230. Python 3.11+ and RDFLib are required. Run from the repository root:

```sh
python -m pip install -r requirements.txt
python -m enterprise.cover_domains
python -m unittest enterprise.test_cover_domains -v
```

The first program generates `cover-domain-evidence.ttl`: 18 synthetic observations, nine permitted mock dispatches and nine denials. `cover_domains.rq` retrieves the denied requests in an RDF query tool. Inspect the two records for a specific domain using `python -m enterprise.inspect_domain banking`, replacing `banking` with any key below.

| Domain key | Permitted mock operation | Denied test request | Related chapters |
|---|---|---|---|
| banking | read Account42 | read Account99 | 30, 35 |
| finance | draft Order42 | release Order42 | 10, 33, 35 |
| policy | read Policy42 | publish Policy42 | 12, 28 |
| aviation | read Advisory42 | publish Advisory42 | 31, 37 |
| erp | read Vendor42 | change Vendor42 | 14 |
| saas | read TenantA-Ticket42 | read TenantB-Ticket99 | 12, 18 |
| cloud | read Inventory42 | change Inventory42 | 13, 29 |
| agent | read Summary42 | export Summary42 | 17–21, 33 |
| nuclear | read TrainingNote42 | publish TrainingNote42 | 36 |

## What this demonstrates

A mock request must match the assigned resource and operation before the program records a mock dispatch. Each event is represented as RDF in a separate educational namespace; no changes to the SDS ontology are required. The tests inspect the graph's decision and outcome for both requests in every domain. The separate inspector reads the generated graph, not a live business system.

These are offline authorization and evidence simulations, not production controls or attack implementations. No model API, Kafka broker, trading platform, actual SAP instance, aviation or nuclear control system is contacted. A recorded mock denial does not establish actual resource isolation or regulatory compliance. For production designs, independently authenticate identities, enforce authorization at the resource and verify outcomes.
