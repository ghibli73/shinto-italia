# Rifinitura dei fotogrammi: carta delle lanterne più ambrata, alone delle luci, vignettatura leggera.
import cv2, numpy as np, sys, os, glob
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
vig = None
for fp in sorted(glob.glob(os.path.join(src, 'f*.png'))):
    out = os.path.join(dst, os.path.basename(fp))
    if os.path.exists(out): continue
    im = cv2.imread(fp); h, w = im.shape[:2]
    b, g, r = cv2.split(im)
    m1 = cv2.subtract(r, 150); m2 = cv2.subtract(r, b)                       # caldo e chiaro
    mask = cv2.min(cv2.multiply(m1, 4), cv2.multiply(cv2.subtract(m2, 40), 4))
    mask = cv2.GaussianBlur(mask, (0, 0), 1.2)
    b2 = cv2.subtract(b, cv2.multiply(b, mask, scale=0.50/255)); g2 = cv2.add(g, cv2.multiply(g, mask, scale=0.05/255))
    im = cv2.merge([b2, g2, r])
    small = cv2.resize(cv2.subtract(im, (165, 165, 165, 0)), (w//4, h//4), interpolation=cv2.INTER_AREA)
    gl = cv2.addWeighted(cv2.GaussianBlur(small, (0, 0), 3), 1.3, cv2.GaussianBlur(small, (0, 0), 12), 1.6, 0)
    im = cv2.add(im, cv2.resize(gl, (w, h), interpolation=cv2.INTER_LINEAR))
    if vig is None:
        yy, xx = np.mgrid[0:h, 0:w]; d = ((xx/w-.5)**2 + (yy/h-.5)**2)**.5
        vig = np.clip(1.06 - .55*d**2.2, 0, 1); vig = cv2.merge([(vig*255).astype(np.uint8)]*3)
    im = cv2.multiply(im, vig, scale=1/255)
    cv2.imwrite(out, im)
