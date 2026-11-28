"""Workshop 3: policy; synthetic only."""
from industry.workshop import CASES, run_case, graph_for

case = next(c for c in CASES if c.domain == 'policy')
allowed, denied = run_case(case)
assert allowed['rows'] == 1
assert denied['rows'] == 0
assert denied['reason'] == case.reason
graph = graph_for([allowed, denied])
for row in graph.query('PREFIX e: <https://example.org/industry-defense/>\nSELECT ?event ?reason ?outcome WHERE {\n  ?event e:domain "policy" ; e:reason ?reason ;\n         e:outcome ?outcome .\n} ORDER BY ?event'):
    print(row.event, row.reason, row.outcome)
