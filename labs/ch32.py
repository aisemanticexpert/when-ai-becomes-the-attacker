"""Synthetic, local educational lab."""
def inventory(): return {'asset':'synthetic-api','owner':'platform'}
def review(asset): return {'owner':asset['owner'],'status':'human_review'}
result=review(inventory()); assert result['status']=='human_review'
print(result)
