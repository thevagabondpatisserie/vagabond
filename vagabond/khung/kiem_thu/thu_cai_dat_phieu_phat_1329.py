"""Ca kiểm v1329: danh sách lỗi và mức gợi ý phiếu phạt sửa ở Cài đặt nhân sự, không phải chờ bản mới
(anh Việt 31/12/2026). Đi muộn mặc định chỉ gợi ý khi trên 5 phút. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import subprocess
from pathlib import Path

from vagabond import bao_cao_ns as bc
from vagabond import phieu_phat_ns as pp
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
HN = datetime.date(2026, 12, 30)


def _khoi(**them):
	return dict({"loi": [{"ten": x["ten"], "mo": x["mo"], "dung": x["dung"]} for x in pp.lay_cd({})["loi"]], "muon_tu": 5, "som_tu": 0, "goi_y_nghi": 1}, **them)


def _muon(phut, cd=None, som=0):
	return [x[0] for x in pp.loi_tu_ca({"k": "di_muon", "muon": phut, "som": som}, cd)]


@ca("v1329 chưa cài gì: đủ chín lỗi cũ, đi muộn trên 5 phút mới gợi ý, về sớm và không chấm công vẫn gợi ý")
def _mac_dinh():
	for tho in ({}, None, [], {"loi": "hỏng", "muon_tu": "abc", "som_tu": -1}):
		cd = pp.lay_cd(tho)
		la("lỗi", tuple(x["ten"] for x in cd["loi"]), pp.TEN_LOI)
		la("mức", (cd["muon_tu"], cd["som_tu"], cd["goi_y_nghi"]), (5, 0, 1))
	la("trễ 5 phút", _muon(5), [])
	la("trễ 6 phút", _muon(6), [pp.MUON])
	la("trễ 2 phút mà về sớm thì chỉ gợi ý về sớm", _muon(2, som=10), [pp.SOM])
	la("câu trên thẻ", pp.cau_goi_y(pp.lay_cd({})), "Đi muộn trên 5 phút, về sớm, có lịch mà không chấm công trong 14 ngày qua, không có đơn")


@ca("v1329 số 0 là số người dùng đã chọn: đi muộn phút nào cũng gợi ý; tắt lỗi hay tắt gợi ý thì hết gợi ý loại đó")
def _ap():
	cd = pp.lay_cd(pp.kiem_cd(_khoi(muon_tu=0, som_tu="20", goi_y_nghi=0))[1])
	la("đọc lại", (cd["muon_tu"], cd["som_tu"], cd["goi_y_nghi"]), (0, 20, 0))
	la("trễ 1 phút", _muon(1, cd), [pp.MUON])
	la("sớm 20 không, 21 có", (_muon(0, cd, 20), _muon(0, cd, 21)), ([], [pp.SOM]))
	la("không gợi ý người không chấm công", pp.loi_tu_ca({"k": "nghi_khong_phep"}, cd), [])
	tat = _khoi()
	for x in tat["loi"]:
		x["dung"] = 0
	cd = pp.lay_cd(pp.kiem_cd(tat)[1])
	la("tắt hết thì vẫn còn Lỗi khác", [x["ten"] for x in pp.loi_dang_dung(cd)], [pp.KHAC])
	la("tắt lỗi thì không gợi ý", (_muon(60, cd, 60), pp.loi_tu_ca({"k": "nghi_khong_phep"}, cd), pp.cau_goi_y(cd)), ([], [], ""))
	r = {"name": "L1", "ngay": "2026-12-29", "nhan_vien": "E1"}
	la("mức cài áp vào danh sách gợi ý", (len(pp.loc_goi_y([(r, {"k": "di_muon", "muon": 9})], set(), [], pp.lay_cd({"muon_tu": 10}))),
		len(pp.loc_goi_y([(r, {"k": "di_muon", "muon": 9})], set(), [], pp.lay_cd({"muon_tu": 8})))), (0, 1))


@ca("v1329 thêm lỗi mới thì lập phiếu được ngay, xoá hay tắt thì không lập mới được; Lỗi khác đứng cuối")
def _them():
	k = _khoi()
	k["loi"] = [x for x in k["loi"] if x["ten"] != "Sai trang phục"] + [{"ten": " Dùng điện thoại  trong ca ", "mo": "Khi đang có khách", "dung": 1}]
	loi, moi = pp.kiem_cd(k)
	la("lưu được", loi, "")
	cd = pp.lay_cd(moi)
	ten = [x["ten"] for x in pp.loi_dang_dung(cd)]
	la("tên gọn khoảng trắng, Lỗi khác cuối", (ten[-2:], "Sai trang phục" in ten), (["Dùng điện thoại trong ca", pp.KHAC], False))
	du = {"loi": "Dùng điện thoại trong ca", "ngay": "2026-12-30", "mo_ta": "Việc thử"}
	la("lập được lỗi mới", pp.kiem(du, HN, ten)[0], "")
	dung("lỗi đã xoá bị chặn", pp.kiem(dict(du, loi="Sai trang phục"), HN, ten)[0])


@ca("v1329 chặn cài đặt hỏng: thiếu ô, tên trống, trùng tên, quá dài, đổi tên hay xoá lỗi hệ thống, số phút sai")
def _chan():
	la("khối đúng", pp.kiem_cd(_khoi())[0], "")
	def them(x):
		k = _khoi()
		k["loi"].append(x)
		return k
	def bo(ten):
		k = _khoi()
		k["loi"] = [x for x in k["loi"] if x["ten"] != ten]
		return k
	thieu = _khoi()
	del thieu["muon_tu"]
	for ten, k in (("rỗng", None), ("thiếu ô", thieu), ("lỗi không phải danh sách", _khoi(loi={})), ("tên trống", them({"ten": "  ", "dung": 1})),
			("trùng tên khác hoa thường", them({"ten": "SAI TRANG PHỤC", "dung": 1})), ("tên dài", them({"ten": "a" * 61})), ("mô tả dài", them({"ten": "a", "mo": "b" * 141})),
			("dòng sai dạng", them("x")), ("quá nhiều", _khoi(loi=[{"ten": str(i)} for i in range(41)])), *(("xoá " + t, bo(t)) for t in pp.HE_THONG),
			*(("phút %r" % (v,), _khoi(muon_tu=v)) for v in ("", None, "abc", -1, 241, "5.5", 5.5, True))):
		loi, moi = pp.kiem_cd(k)
		dung("chặn " + ten, bool(loi) and moi is None)


@ca("v1329 nhóm Phiếu phạt trong Cài đặt nhân sự nói số lỗi đang dùng; màn cài đặt chạy thật trong node")
def _man():
	la("nhãn", (bc.nhan_phieu_phat(None), bc.nhan_phieu_phat(pp.lay_cd({}))), (("Chưa khai", "x"), ("9 lỗi đang dùng", "g")))
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/cai_dat_phieu_phat_1329.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	dung("đủ ca", "ca dat" in r.stdout)
