"""Inspect one domain's generated evidence graph; no external connections."""
import argparse
import contextlib
import io
from rdflib import Literal
from enterprise.cover_domains import CASES, E, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('domain', choices=[case[0] for case in CASES])
    args = parser.parse_args()
    with contextlib.redirect_stdout(io.StringIO()):
        graph = run()
    query = '''PREFIX e: <https://example.org/cover-defense/>
    SELECT ?event ?resource ?operation ?decision ?outcome WHERE {
      ?event e:domain ?domain ; e:requestedResource ?resource ;
             e:operation ?operation ; e:decision ?decision ; e:outcome ?outcome .
    } ORDER BY ?event'''
    for row in graph.query(query, initBindings={'domain': Literal(args.domain)}):
        print(f'{row.operation} {row.resource}: {row.decision} ({row.outcome})')


if __name__ == '__main__':
    main()
