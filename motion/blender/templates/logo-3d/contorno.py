# Extrai a silhueta externa de um logo PNG com alfa (reamostrada a cada ~6 px).
# Uso: python contorno.py LOGO.png SAIDA_contorno.json
import cv2, numpy as np, json, sys
im = cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED)
assert im is not None and im.shape[2] == 4, 'logo precisa ser PNG com alfa'
m = (im[:, :, 3] > 128).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
m = cv2.GaussianBlur(m, (15, 15), 0); m = (m > 127).astype(np.uint8) * 255
n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, 4]); m = (lab == k).astype(np.uint8) * 255
m = cv2.erode(m, np.ones((7, 7), np.uint8))  # tira a franja vermelha da borda
c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float)
cc = np.r_[c, c[:1]]
d = np.r_[0, np.cumsum(np.hypot(*np.diff(cc, axis=0).T))]
s = np.arange(0, d[-1], 6.0)
pts = np.c_[np.interp(s, d, cc[:, 0]), np.interp(s, d, cc[:, 1])]
json.dump({"w": im.shape[1], "h": im.shape[0], "pts": pts.round(2).tolist()}, open(sys.argv[2], 'w'))
print(len(pts))
