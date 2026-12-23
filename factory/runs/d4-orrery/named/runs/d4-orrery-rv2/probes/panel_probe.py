import sys; sys.path[:0]=['.','tests']
import tests.kinds as TK
print([n for n in dir(TK) if not n.startswith('__')])
print(TK.__file__)
