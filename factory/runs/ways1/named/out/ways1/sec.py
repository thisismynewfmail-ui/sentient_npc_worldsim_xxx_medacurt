from lib import *
def xz(sp,y,x0,x1,z0,z1):
    print('y',y,'x',x0); [print('%4d '%z+''.join('#' if sp.solid(x,y,z) else '.' for x in range(x0,x1+1))) for z in range(z0,z1+1)]
def xy(sp,z,x0,x1,y0,y1):
    print('z',z,'x',x0); [print('%4d '%y+''.join('#' if sp.solid(x,y,z) else '.' for x in range(x0,x1+1))) for y in range(y1,y0-1,-1)]
def zy(sp,x,z0,z1,y0,y1):
    print('x',x,'z',z0); [print('%4d '%y+''.join('#' if sp.solid(x,y,z) else '.' for z in range(z0,z1+1))) for y in range(y1,y0-1,-1)]
