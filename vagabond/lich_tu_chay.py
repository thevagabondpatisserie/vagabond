"""Chỗ còn thiếu người sau khi đã gửi lịch: đếm ca thiếu và xếp người vào.

v955 từng là Lịch tự chạy (chép lịch tuần trước rồi tự gửi). v1234 bỏ phần đó vì mỗi tuần mỗi khác, thay bằng Máy đề
xuất lịch (de_xuat_lich.py); ở đây chỉ còn phần người phụ trách xử chỗ thiếu.
"""

import datetime

import frappe

from vagabond import bo_phan_chung
from vagabond import cham_cong as cc
from vagabond import tu_lo_lich as tl

DU_NGUOI = "Ca này đã đủ người hoặc đã qua. Mở lại màn để xem chỗ còn thiếu."


# ------------------------------------------------------------- đọc

def cho_trong(cd, bo_phan, tuan):
	"""Các ca còn thiếu người trong tuần. Chỉ tính ca, điểm mà bộ phận đang thật sự dùng (có người làm tuần
	trước hoặc tuần này): ca khai chung cho mọi điểm không bị báo thiếu ở điểm bộ phận không làm."""
	ds = cc.dong_lich({"bo_phan": bo_phan, "ngay": ["between", [tuan - datetime.timedelta(days=7), tuan + datetime.timedelta(days=6)]],
		"trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0})
	nghi = cc.ma_nghi(ds)
	dung, co = set(), {}
	for r in ds:
		dung.add((r.ca, r.diem or ""))
		if r.name not in nghi:
			k = (cc.ngay(r.ngay), r.ca, r.diem or "")
			co[k] = co.get(k, 0) + 1
	khai = {c["ma"]: c for c in cd["ca"]}
	ra = []
	for i in range(7):
		d = tuan + datetime.timedelta(days=i)
		for o in cc.lua_chon_dang_ky(cd, bo_phan):
			c = khai[o["ca"]]
			thieu = cc.so_nguoi_ca(cd, bo_phan, c)[0] - co.get((d, o["ca"], o["diem"] or ""), 0)
			if thieu > 0 and (o["ca"], o["diem"] or "") in dung:
				ra.append({"ngay": str(d), "ten_ngay": cc.ten_ngay(d), "ca": o["ca"], "diem": o["diem"] or "", "ten_ca": c["ten"], "ten_diem": o.get("ten_diem") or "",
					"gio_vao": c["vao"], "gio_ra": c["ra"], "nghi_giua": c.get("nghi_giua"), "thieu": thieu})
	return ra


def nguoi_ranh(cd, bo_phan, tuan, ds_cho):
	"""([người, số giờ đã có, các chỗ nhận được]) của bộ phận, người ít giờ đứng trước. Cùng luật với tự nhận ca:
	hôm đó chưa có ca, không nghỉ. Không chặn theo giờ tuần (v1008)."""
	nv = cc._nhan_vien_bp(bo_phan)
	ma = [n["nhan_vien"] for n in nv]
	den = tuan + datetime.timedelta(days=6)
	lich, nghi = tl._lich(ma, tuan, den), tl._nghi(tuan, den, ma)
	ra = []
	for n in nv:
		cua = lich[n["nhan_vien"]]
		ra.append({"nhan_vien": n["nhan_vien"], "ho_ten": n["ho_ten"], "loai_nv": n["loai_nv"], "phut": tl.phut_tuan(cua, tuan),
			"nhan_duoc": [x for x in ds_cho if not tl.ly_do_khong_nhan(x, cua, nghi.get(n["nhan_vien"]))]})
	return sorted(ra, key=lambda x: (x["phut"], x["ho_ten"]))


def cho_xep_lich(cd, ds_xem, ds_duoc, tuan, diem, pv):
	"""Phần thêm của màn Xếp lịch, chỉ bộ phận bật Nhân viên tự lo lịch. con_thieu: tuần đang xem đã gửi hết mà còn
	ca chưa đủ người. thieu_sau: đang xem tuần này mà tuần sau đã gửi còn thiếu thì chỉ đường tới đúng chỗ."""
	from vagabond.onboard import _ten_bp
	hn, mot = cc._hom_nay(), datetime.timedelta(days=7)
	bat = [b for b in set(ds_xem) | set(ds_duoc) if tl.cai_dat_bp(cd, b)[0]]
	ra, sau = [], []

	def da_gui(ds, t):
		"""Bộ phận đã gửi hết lịch tuần t: có ca Đã gửi, không còn ca Nháp."""
		tt = {}
		for r in cc.dong_lich({"bo_phan": ["in", ds or [""]], "ngay": ["between", [t, t + datetime.timedelta(days=6)]], "trang_thai": ["in", [cc.NHAP, cc.DA_GUI]], "phat_sinh": 0}):
			tt.setdefault(r.bo_phan, set()).add(r.trang_thai)
		return [b for b in ds if tt.get(b) == {cc.DA_GUI}]
	if tuan >= cc.dau_tuan(hn):
		for b in da_gui([b for b in ds_xem if b in bat], tuan):
			thieu = [x for x in cho_trong(cd, b, tuan) if cc.ngay(x["ngay"]) >= hn and (not diem or x["diem"] in ("", diem))]
			if thieu:
				ra.append({"bo_phan": b, "ten": _ten_bp(b), "thieu": thieu})
	if tuan == cc.dau_tuan(hn):
		for b in da_gui([b for b in ds_duoc if b in bat], tuan + mot):
			dem = {}
			for x in cho_trong(cd, b, tuan + mot):
				if cc._trong_pham_vi({"bo_phan": b, "diem": x["diem"]}, pv):
					dem[x["diem"]] = dem.get(x["diem"], 0) + x["thieu"]
			sau += [{"bo_phan": b, "ten": _ten_bp(b), "diem": d, "so": n} for d, n in sorted(dem.items())]
	return {"con_thieu": ra, "thieu_sau": sau}


# ------------------------------------------------------------- người phụ trách xử chỗ thiếu

def _cho_cua(cd, bo_phan, ngay_ca, ca, diem):
	d = cc.ngay(ngay_ca)
	x = next((x for x in cho_trong(cd, bo_phan, cc.dau_tuan(d)) if (x["ngay"], x["ca"], x["diem"]) == (str(d), ca, diem or "")), None) if d and d >= cc._hom_nay() else None
	if not x:
		frappe.throw(DU_NGUOI)
	return d, x


@frappe.whitelist()
def nguoi_cho(bo_phan=None, ngay_ca=None, ca=None, diem=None):
	"""Người nhận được một chỗ còn thiếu, người ít giờ tuần đó đứng trước."""
	cc._kiem_quan_ly("xep_lich")
	cc._kiem_pham_vi_xep(diem, bo_phan)
	cd = cc._cd()
	d, x = _cho_cua(cd, bo_phan, ngay_ca, ca, diem)
	return [{"nhan_vien": n["nhan_vien"], "ho_ten": n["ho_ten"], "loai_nv": n["loai_nv"], "gio": tl.chu_gio(n["phut"])}
		for n in nguoi_ranh(cd, bo_phan, cc.dau_tuan(d), [x]) if n["nhan_duoc"]]


@frappe.whitelist(methods=["POST"])
def xep_vao(bo_phan=None, ngay_ca=None, ca=None, diem=None, nhan_vien=None):
	"""Xếp một người vào chỗ còn thiếu: vào lịch Đã gửi luôn và báo người đó, không phải gửi lại cả tuần."""
	cc._kiem_quan_ly("xep_lich")
	cc._kiem_pham_vi_xep(diem, bo_phan)
	cd = cc._cd()
	bo_phan_chung.khoa(bo_phan)
	d, x = _cho_cua(cd, bo_phan, ngay_ca, ca, diem)
	# Đếm lại bằng phép đọc có khoá: người khác vừa lấp chỗ này thì phép đọc thường vẫn thấy còn trống.
	if tl.so_dung_ca(d, bo_phan, ca, x["diem"]) >= cc.so_nguoi_ca(cd, bo_phan, next(c for c in cd["ca"] if c["ma"] == ca))[0]:
		frappe.throw(DU_NGUOI)
	if nhan_vien not in [n["nhan_vien"] for n in cc._nhan_vien_bp(bo_phan)]:
		frappe.throw("Người này không thuộc bộ phận của ca.")
	loi = tl.ly_do_khong_nhan(x, tl._lich_khoa(nhan_vien, d), tl._nghi(d, d, [nhan_vien]).get(nhan_vien))
	if loi:
		frappe.throw(loi.replace("Bạn đã", "Người này đã").replace("bạn đã", "người này đã").replace("bạn", "người này"))
	ma = cc._xep_them(str(d), ca, nhan_vien, diem)["ma"]
	cc.gui_dong([frappe._dict(name=ma)])
	tl._bao(tl._tai_khoan([nhan_vien]), "Bạn có thêm ca", "%s %s, %s - %s." % (x["ten_ca"], x["ten_ngay"], x["gio_vao"], x["gio_ra"]), "/bep/lich-lam-viec", "them-%s" % ma)
	return {"ma": ma}
