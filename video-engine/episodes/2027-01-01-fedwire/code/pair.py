import sys,cv2,numpy as np
I=[cv2.imread(f'frames/tout/{k}.jpg')[130:1640] for k in sys.argv[2:]];cv2.imwrite(sys.argv[1],np.hstack(I),[1,90])
