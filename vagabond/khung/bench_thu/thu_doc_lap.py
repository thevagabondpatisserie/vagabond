"""THỬ NGHIỆM #1120, không merge: mỗi tệp ca chạy một mình trong tiến trình con mới.
Trả lời: ca nào chỉ xanh nhờ ca khác chạy trước? Bước sớm sẽ đỏ oan với những ca đó."""
import json
import os
import sys
import time

import frappe

from vagabond.khung.bench_thu.chay_ci import cam_ra_ngoai, kiem_moi_truong

with kiem_moi_truong():
	from vagabond.khung.kiem_that import nen
	from vagabond.khung.kiem_that.cua import chay as chay_cua
mon = lambda c: c[1].__module__.rsplit(".", 1)[-1]
goc = list(nen.CA)
ds = list(dict.fromkeys(mon(c) for c in goc))[::-1]
do = 0
for m in ds:
	r, w = os.pipe()
	pid = os.fork()
	if not pid:
		os.close(r)
		t = time.time()
		try:
			with kiem_moi_truong():
				frappe.clear_cache()
				nen.CA[:] = [c for c in goc if mon(c) == m]
				with cam_ra_ngoai():
					kq = chay_cua(im=1)
			ra = {"m": m, "giay": round(time.time() - t, 1), "ca": kq["da_chay"], "hong": kq["hong"], "loi": [(k["ca"][:120], str(k["loi"])[-600:]) for k in kq["ket_qua"]]}
		except BaseException as e:
			ra = {"m": m, "ca": 0, "hong": 1, "loi": [("khung", repr(e)[-800:])]}
		with os.fdopen(w, "w") as f:
			f.write(json.dumps(ra, ensure_ascii=False))
		os._exit(0)
	os.close(w)
	with os.fdopen(r) as f:
		ra = json.loads(f.read())
	os.waitpid(pid, 0)
	do += ra["hong"]
	print("DOCLAP " + json.dumps(ra, ensure_ascii=False), flush=True)
print("TONG tep %d ca do %d" % (len(ds), do), flush=True)
sys.exit(1)
