from PIL import Image; import numpy as np
f=lambda l:1-np.asarray(Image.open(f'/tmp/enc/{l}.png').convert('L'))[...,None]/255.
cu,mk,sk=f('F.Cu'),f('F.Mask'),f('F.Silkscreen')
im=np.array([12,66,36.])*(1-cu)+np.array([24,104,56.])*cu
im=im*(1-mk)+np.array([205,200,180.])*mk; im=im*(1-sk*(1-mk))+np.array([240,242,238.])*sk*(1-mk)
Image.fromarray(im.astype('uint8')).save('/tmp/enc/site/board.jpg',quality=82)
