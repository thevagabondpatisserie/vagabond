"""Bước chạy SỚM của bench (#1120): ca liên quan diff, trước hai lượt đầy đủ.

	cd $VGB_BENCH/sites && ../env/bin/python -m vagabond.khung.bench_thu.chay_som

Có ca đỏ thì thoát đỏ ngay, khỏi chờ hai lượt. Xanh ở đây KHÔNG phải là đạt: hai lượt
đầy đủ vẫn chạy sau, trong tiến trình riêng. Không chọn được ca thì đi tiếp, không chặn.
VGB_CA_SOM=thu_a,thu_b chỉ định tay tệp ca để chạy lại đúng ca đỏ.
"""

import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

from vagabond.khung.bench_thu import bao_do, chon_ca

TRAN_GIAY = 180
GOC = Path(__file__).resolve().parents[3]


def chon_mo_dun():
	return ["thu_mon_moi_web_1334"]  # nhánh thử tạm, không merge
	tay = [t.strip() for t in os.environ.get("VGB_CA_SOM", "").split(",") if t.strip()]
	if tay:
		return tay
	# Checkout của CI chỉ có một commit. Lấy thêm lịch sử không kèm nội dung tệp để tìm chỗ rẽ nhánh.
	subprocess.run(["git", "-C", str(GOC), "fetch", "-q", "--filter=blob:none", "--unshallow", "origin",
		"+refs/heads/main:refs/remotes/origin/main", os.environ.get("VGB_SHA") or "HEAD"], check=False, timeout=120)
	doi = chon_ca.tep_doi_cua(GOC)
	chon = chon_ca.chon(doi, chon_ca.doc_nguon_ca(GOC), chon_ca.doc_ten_doctype(GOC, doi))
	print("Diff có %d tệp, chọn %d tệp ca: %s" % (len(doi), len(chon), ", ".join(chon)), flush=True)
	return chon


def chay(mo_dun):
	import frappe

	from vagabond.khung.bench_thu.chay_ci import cam_ra_ngoai, kiem_moi_truong

	tep = Path(os.environ["VGB_ARTIFACTS"])
	tep.mkdir(parents=True, exist_ok=True)
	so = bao_do.SoGio()
	with kiem_moi_truong():
		from vagabond.khung.kiem_that import nen
		from vagabond.khung.kiem_that.cua import chay as chay_cua

		co = {ham.__module__.rsplit(".", 1)[-1] for _, ham in nen.CA}
		thieu = [m for m in mo_dun if m not in co]
		if thieu:
			# Tệp ca có mà cua.py chưa nạp thì hai lượt đầy đủ cũng không chạy nó.
			print("::warning title=Tệp ca chưa đăng ký::%s chưa có ca nào được nạp ở cua.py" % ", ".join(thieu))
		thu_tu = {m: i for i, m in enumerate(mo_dun)}
		mon = lambda ca: ca[1].__module__.rsplit(".", 1)[-1]
		goc = list(nen.CA)
		# Ca của chính PR lên trước, trong cùng tệp giữ nguyên thứ tự đăng ký.
		nen.CA.sort(key=lambda ca: thu_tu.get(mon(ca), len(thu_tu)))
		try:
			with bao_do.theo_doi(nen, so, "sớm", chi=lambda ten, ham: mon((ten, ham)) in thu_tu,
					tran_giay=TRAN_GIAY), cam_ra_ngoai():
				kq = chay_cua(im=1)
		finally:
			nen.CA[:] = goc
			frappe.db.rollback()
			# Hai lượt đầy đủ bắt đầu với bộ đệm sạch, không hưởng bộ đệm bước này để lại.
			frappe.clear_cache()
	(tep / "luot-som.json").write_text(json.dumps(kq, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
	loi = {d["ca"]: d["loi"] for d in kq["ket_qua"]}
	bao_do.luu(tep, "som", so, bao_do.tom_tat("Ca liên quan diff, chạy sớm", so, loi, bao_do.cach_chay_lai))
	print("Bước sớm: %d ca, %d đỏ, %d để lại." % (kq["da_chay"], kq["hong"], len(so.bo_qua())), flush=True)
	# Ca đỏ vì lệch Cài đặt chỉ khung mới thấy, sổ giờ không thấy: in nốt.
	for ten in loi:
		if ten not in so.da_bao:
			print(bao_do.dong_bao(ten, "", loi[ten], 0), flush=True)
	return not kq["hong"]


if __name__ == "__main__":
	try:
		chon = chon_mo_dun()
	except Exception:
		print("::warning title=Không chọn được ca chạy sớm::Đi thẳng hai lượt đầy đủ.")
		traceback.print_exc()
		sys.exit(0)
	if not chon:
		print("Không có ca bench nào liên quan diff. Đi thẳng hai lượt đầy đủ.")
		sys.exit(0)
	if not chay(chon):
		print("DỪNG SỚM: có ca liên quan diff đang đỏ. Hai lượt đầy đủ CHƯA chạy.")
		sys.exit(1)
