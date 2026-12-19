from readers import *
assert read(e)['invocation']['status']=='partial'
assert not ledger.exists()
# The first publication in this trial is now the equivalent edit.
partial()
first()
final()
