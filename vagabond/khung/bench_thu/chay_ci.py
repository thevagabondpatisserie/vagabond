"""Chạy trên bench GitHub dùng một lần, hai lượt cùng bộ nhớ Python.

Không dùng `bench execute`: cửa đó có nhánh eval thử lại khi hàm ném lỗi.
Runner này ghi bằng chứng rồi thoát đỏ ngay khi khung mất an toàn.
"""

import json
import os
import socket
import subprocess
import sys
import traceback
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import frappe

from vagabond.khung.bench_thu import bao_do


@contextmanager
def kiem_moi_truong():
	"""Mở site thử của CI, từ chối mọi nơi khác. Xong thì lùi và đóng."""
	if os.environ.get("GITHUB_ACTIONS") != "true":
		raise RuntimeError("Chỉ chạy trên GitHub Actions, không dùng với site thật.")
	frappe.init(site="bench-ci.localhost", sites_path=".")
	frappe.connect()
	try:
		if not frappe.conf.get("vagabond_bench_thu"):
			raise RuntimeError("Thiếu khoá bench thử.")
		frappe.set_user("Administrator")
		from vagabond.khung.kiem_that.cua import chay as chay_cua
		from vagabond.khung.kiem_that import nen

		# Không có worker/scheduler chạy. Chặn kết nối ra ngoài kể cả hook quên
		# đọc cờ thử; MariaDB/Redis nằm ở loopback và vẫn chạy thật.
		ket_noi = socket.socket.connect

		def chi_noi_bo(sock, dia_chi):
			if isinstance(dia_chi, tuple) and dia_chi[0] not in ("127.0.0.1", "::1", "localhost"):
				raise RuntimeError("Bench cấm kết nối ra ngoài: %s" % dia_chi[0])
			return ket_noi(sock, dia_chi)

		co_243 = [ten for ten, _ in nen.CA if ten.startswith("#243 ")]
		if len(co_243) != 12:
			raise RuntimeError("Phải đăng ký đủ 12 ca #243, nhận %s" % len(co_243))
		with patch.object(socket.socket, "connect", chi_noi_bo):
			for luot in (1, 2):
				# Lượt trước đã lùi hết dữ liệu nhưng khoá dòng còn giữ tới khi giao
				# dịch kết thúc. Lùi hẳn để ca dùng kết nối riêng không chờ khoá cũ.
				frappe.db.rollback()
				kq = chay_cua(im=0)
				ket.append(kq)
				(tep / ("luot-%s.json" % luot)).write_text(
					json.dumps(kq, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
				print("Lượt %s: %s" % (luot, json.dumps(kq, ensure_ascii=False, default=str)), flush=True)
				if not kq.get("sach") or kq.get("mat_diem_luu") or kq.get("chung_tu_con_sot") or kq.get("so_luong_lech"):
					raise RuntimeError("Mất an toàn hoàn nguyên, không chạy lượt sau.")
				if kq.get("chua_chay") or kq.get("da_chay") != len(nen.CA):
					raise RuntimeError("Bộ kiểm chưa chạy đủ ca.")
		# Không bỏ qua lỗi cũ. Hai lượt được ghi đủ để phân biệt lỗi nền và
		# lỗi trạng thái còn sót; bất kỳ ca đỏ nào vẫn làm job đỏ.
		dat_bo = not any(kq.get("hong") for kq in ket)
		print("%s: hai lượt đầy đủ, không còn chứng từ thử." % ("PASS" if dat_bo else "FAIL"))
		# Hai cửa phát hành dùng SI riêng; chỉ HTTP cuối được giả lập.
		from vagabond.khung.bench_thu.kiem_minvoice_243 import chay as chay_minvoice
		try:
			with patch.object(socket.socket, "connect", chi_noi_bo):
				kq = chay_minvoice()
		except Exception:
			kq = {"dat": False, "loi": traceback.format_exc()}
		(tep / "minvoice-243.json").write_text(
			json.dumps(kq, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
		print("M-Invoice: " + json.dumps(kq, ensure_ascii=False, default=str), flush=True)
		# #266 vòng 2: năm finding của Codex chạy thật qua Server Script với
		# HTTP giả, gồm thứ tự ngày cũ, đồng thời, backlog và phạm vi phát hành.
		from vagabond.khung.bench_thu.kiem_hddt_266 import chay as chay_hddt266
		try:
			with patch.object(socket.socket, "connect", chi_noi_bo):
				kq266 = chay_hddt266()
		except Exception:
			kq266 = {"dat": False, "loi": traceback.format_exc()}
		(tep / "hddt-266.json").write_text(
			json.dumps(kq266, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
		print("HĐĐT #266: " + json.dumps(kq266, ensure_ascii=False, default=str), flush=True)
		return dat_bo and bool(kq.get("dat")) and bool(kq266.get("dat"))
	except Exception:
		(tep / "loi.txt").write_text(traceback.format_exc(), encoding="utf-8")
		raise
		yield
	finally:
		frappe.db.rollback()
		frappe.destroy()


def cam_ra_ngoai():
	"""Không có worker/scheduler chạy. Chặn kết nối ra ngoài kể cả hook quên
	đọc cờ thử; MariaDB/Redis nằm ở loopback và vẫn chạy thật."""
	ket_noi = socket.socket.connect

	def chi_noi_bo(sock, dia_chi):
		if isinstance(dia_chi, tuple) and dia_chi[0] not in ("127.0.0.1", "::1", "localhost"):
			raise RuntimeError("Bench cấm kết nối ra ngoài: %s" % dia_chi[0])
		return ket_noi(sock, dia_chi)
	return patch.object(socket.socket, "connect", chi_noi_bo)


def hai_luot(nen, chay_cua, so, ghi):
	"""Hai lượt trong cùng tiến trình. Trả về danh sách kết quả từng lượt.

	Lượt một xanh thì lượt hai chạy ĐỦ mọi ca để bắt trạng thái còn sót. Lượt một đỏ thì job
	chắc chắn đỏ, lượt hai chỉ chạy lại các ca đỏ: đỏ lại là lỗi thật, xanh lại là lỗi do
	trạng thái hoặc thứ tự (#1120: 14 lượt đỏ gần nhất, lượt hai đỏ y hệt lượt một).
	"""
	ket = []
	du = len(nen.CA)
	for luot in (1, 2):
		do = set(bao_do.ca_do(ket[0])) if ket else set()
		with bao_do.theo_doi(nen, so, luot, chi=(lambda ten, ham: ten in do) if do else None):
			phai_chay = len(nen.CA)
			kq = chay_cua(im=0)
		kq["chi_chay_lai_ca_do"] = bool(do)
		ket.append(kq)
		ghi(luot, kq)
		if not kq.get("sach") or kq.get("mat_diem_luu") or kq.get("chung_tu_con_sot") or kq.get("so_luong_lech"):
			raise RuntimeError("Mất an toàn hoàn nguyên, không chạy lượt sau.")
		if kq.get("chua_chay") or kq.get("da_chay") != phai_chay or (not do and phai_chay != du):
			raise RuntimeError("Bộ kiểm chưa chạy đủ ca.")
	return ket


def dat_hai_luot(ket, du):
	"""Chỉ đạt khi cả hai lượt chạy đủ `du` ca và không ca nào đỏ."""
	return len(ket) == 2 and all(kq.get("da_chay") == du and not kq.get("hong") for kq in ket)


def chay():
	tep = Path(os.environ["VGB_ARTIFACTS"])
	tep.mkdir(parents=True, exist_ok=True)
	try:
		with kiem_moi_truong():
			return _chay(tep)
	except Exception:
		(tep / "loi.txt").write_text(traceback.format_exc(), encoding="utf-8")
		raise


def _chay(tep):
	from vagabond.khung.kiem_that.cua import chay as chay_cua
	from vagabond.khung.kiem_that import nen

	co_243 = [ten for ten, _ in nen.CA if ten.startswith("#243 ")]
	if len(co_243) != 12:
		raise RuntimeError("Phải đăng ký đủ 12 ca #243, nhận %s" % len(co_243))
	ket = []

	def ghi(luot, kq):
		ket.append(kq)
		(tep / ("luot-%s.json" % luot)).write_text(
			json.dumps(kq, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
		print("Lượt %s: %s" % (luot, json.dumps(kq, ensure_ascii=False, default=str)), flush=True)

	du, so = len(nen.CA), bao_do.SoGio()
	try:
		with cam_ra_ngoai():
			hai_luot(nen, chay_cua, so, ghi)
	finally:
		loi = {d["ca"]: d["loi"] for kq in ket for d in kq["ket_qua"] if not d["dat"]}
		bao_do.luu(tep, "hai-luot", so, bao_do.tom_tat("Hai lượt đầy đủ", so, loi, bao_do.cach_chay_lai))
	# Không bỏ qua lỗi cũ: bất kỳ ca đỏ nào vẫn làm job đỏ.
	dat_bo = dat_hai_luot(ket, du)
	for ten in (set(bao_do.ca_do(ket[0])) - set(bao_do.ca_do(ket[1]))):
		print("Đỏ lượt một, xanh khi chạy lại (phụ thuộc trạng thái hoặc thứ tự): " + ten, flush=True)
	print("PASS: hai lượt đầy đủ, không còn chứng từ thử." if dat_bo
		else "FAIL: có ca đỏ, không còn chứng từ thử.")
	# Hai cửa phát hành dùng SI riêng; chỉ HTTP cuối được giả lập.
	from vagabond.khung.bench_thu.kiem_minvoice_243 import chay as chay_minvoice
	try:
		with cam_ra_ngoai():
			kq = chay_minvoice()
	except Exception:
		kq = {"dat": False, "loi": traceback.format_exc()}
	(tep / "minvoice-243.json").write_text(
		json.dumps(kq, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
	print("M-Invoice: " + json.dumps(kq, ensure_ascii=False, default=str), flush=True)
	# #266 vòng 2: năm finding của Codex chạy thật qua Server Script với
	# HTTP giả, gồm thứ tự ngày cũ, đồng thời, backlog và phạm vi phát hành.
	from vagabond.khung.bench_thu.kiem_hddt_266 import chay as chay_hddt266
	try:
		with cam_ra_ngoai():
			kq266 = chay_hddt266()
	except Exception:
		kq266 = {"dat": False, "loi": traceback.format_exc()}
	(tep / "hddt-266.json").write_text(
		json.dumps(kq266, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
	print("HĐĐT #266: " + json.dumps(kq266, ensure_ascii=False, default=str), flush=True)
	return dat_bo and bool(kq.get("dat")) and bool(kq266.get("dat"))


if __name__ == "__main__":
	web_http = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.web_http_245"], check=False)
	if web_http.returncode:
		raise RuntimeError("Cửa HTTPS/cookie/đồng thời web chưa đạt.")
	# Kiểm web trong cùng bench riêng trước các bộ nghiệp vụ hiện hành.
	web = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.chay_web_245"], check=False)
	if web.returncode:
		raise RuntimeError("Cửa editor/đặt bàn/thành viên chưa đạt.")
	subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.do_khoa_web_476"], check=True)
	do_khoa = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.do_khoa_476"], check=False)
	if do_khoa.returncode:
		raise RuntimeError("Không hoàn tất đo khóa P2 #476.")
	dat = chay()
	# Kịch bản này cố ý commit và mở nhiều kết nối. Chỉ chạy sau khi bộ
	# điểm lưu đã kết thúc sạch, trên site dùng một lần của GitHub.
	kho = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.kho_tang_243"], check=False)
	app = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.doi_chieu_247"], check=False)
	bo476 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.bo_sao_ke_476"], check=False)
	thu476 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.thu_dong_thoi_476"], check=False)
	ton476 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.giu_ton_web_476"], check=False)
	# v808 (#761): hai máy quầy tranh giữ lượt cà thẻ cùng một bill, hai kết nối thật.
	thu_no808 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.thu_no_dong_thoi_808"], check=False)
	# v1073 (Codex #1052): hai yêu cầu chụp hình tranh một cái bánh, hai kết nối thật.
	chup1073 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.chup_hinh_dong_thoi_1073"], check=False)
	# v1172 (Codex #1174): hai người cùng giao bù, cùng trả nhà cung cấp trên một phiếu, hai kết nối thật.
	kho1172 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.giao_bu_dong_thoi_1172"], check=False)
	# Render và HTTP upload chạy sau bộ hoàn nguyên, trên site dùng một lần.
	qr474 = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.qr_474"], check=False)
	in_app = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.in_app_263"], check=False)
	phan_bo = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.phan_bo_247"], check=False)
	can_tru = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.can_tru_262"], check=False)
	don_dep = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.don_dep_284"], check=False)
	tra_truoc = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.tra_truoc_336"], check=False)
	cong_thuc = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.cong_thuc_334"], check=False)
	# UI Nghệ sĩ công nghệ PR 1: công tắc giao diện trên trang /bep thật, theo từng tài khoản, không qua bộ nhớ đệm.
	ui_b = subprocess.run([sys.executable, "-m", "vagabond.khung.bench_thu.giao_dien_ui_b"], check=False)
	if ui_b.returncode or kho1172.returncode or chup1073.returncode or thu_no808.returncode or thu476.returncode or ton476.returncode or bo476.returncode or qr474.returncode or cong_thuc.returncode or tra_truoc.returncode or not dat or kho.returncode or app.returncode or in_app.returncode or phan_bo.returncode or can_tru.returncode or don_dep.returncode:
		raise RuntimeError("Có cửa tích hợp đỏ. Đọc JSON từng lượt, M-Invoice và kho; không phát hành.")
