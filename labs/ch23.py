"""Synthetic, local educational lab."""
events=[{'stage':'retrieval','evidence':'simulation'},
        {'stage':'tool_execution','evidence':'observation'}]
for e in events:
    assert e['evidence'] in {'simulation','observation','confirmed'}
    print(e['stage'],e['evidence'])
