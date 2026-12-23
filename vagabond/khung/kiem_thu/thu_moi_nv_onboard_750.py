# -*- coding: utf-8 -*-
"""v750 Mời nhân viên từ đề xuất onboard đã duyệt, chức vụ và loại nhân viên như iPOS HRM, nút
Chấm công lớn đầu phân hệ Nhân sự (anh Việt 08/12/2026, chọn 2A và 3A).

Ca ở đây chạy phép THUẦN của vagabond/moi_nhan_vien.py: form mời thủ công có chức vụ, loại
nhân viên; loại nhân viên suy từ đề xuất; điểm làm theo tên nơi làm; chức vụ quản lý cấp quyền
vào khối Cài đặt chấm công (chỉ thêm, không bớt, không đè người phụ trách điểm). Hành vi màn
ở hanh_vi/moi_nhan_vien_741.js và hanh_vi/nut_cham_cong_750.js. Dữ liệu giả cùng dạng.
"""

import copy

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import moi_nhan_vien as m

BP = {"BEP", "QUAY"}
DIEM = {"d1": "Quầy Giả Một", "nvt": "Bếp Giả Hai"}
NV = {"loai": "nhan_vien", "ho_ten": "Phan Gia Huy", "email": "huy@vi-du.vn", "bo_phan": "BEP",
	"loai_nv": "Bán thời gian"}
U = "ql@vi-du.vn"


def _form(**k):
	d = dict(NV)
	d.update(k)
	return m.kiem_moi(d, BP, DIEM)


@ca("v750 form mời thủ công: chức vụ trống là Nhân viên, chức vụ lạ bị chặn, loại nhân viên bắt buộc")
def _chuc_vu_loai():
	loi, ra = _form()
	la("không lỗi", loi, "")
	la("mặc định Nhân viên", ra["chuc_vu"], "nhan_vien")
	la("loại nhân viên", ra["loai_nv"], "Bán thời gian")
	dung("cấp quản lý lạ", _form(chuc_vu="giam_doc")[0].startswith("Cấp quản lý không hợp lệ"))
	dung("thiếu loại nhân viên", _form(loai_nv="")[0].startswith("Chưa chọn loại nhân viên"))
	dung("loại nhân viên lạ (mã cũ Theo giờ)", _form(loai_nv="Theo giờ")[0].startswith("Chưa chọn loại nhân viên"))
	la("Quản lý bộ phận", _form(chuc_vu="ql_bo_phan")[1]["chuc_vu"], "ql_bo_phan")


@ca("v750 Quản lý điểm bán phải chọn chi nhánh có trong Cài đặt chấm công")
def _ql_diem_can_diem():
	dung("thiếu chi nhánh", _form(chuc_vu="ql_diem")[0].startswith("Quản lý điểm bán cần chọn chi nhánh"))
	la("có chi nhánh", _form(chuc_vu="ql_diem", diem="d1")[0], "")
	dung("chi nhánh lạ", _form(chuc_vu="ql_diem", diem="d9")[0].startswith("Điểm làm đã chọn không còn"))


@ca("v750 Phòng Nhân sự (đối tác) không mang chức vụ, loại nhân viên")
def _pns():
	loi, ra = m.kiem_moi({"loai": "pns", "ho_ten": "NS Giả", "email": "ns@doi-tac.vn"}, BP, DIEM)
	la("không lỗi", loi, "")
	la("không chức vụ", (ra["chuc_vu"], ra["loai_nv"]), ("", ""))


@ca("v750 loại nhân viên suy từ đề xuất onboard: lương giờ là bán thời gian, lương tháng là toàn thời gian")
def _loai_tu_ob():
	la("theo giờ", m.loai_nv_tu_onboard("Theo giờ", "Toàn thời gian"), "Bán thời gian")
	la("theo tháng", m.loai_nv_tu_onboard("Theo tháng", "Bán thời gian"), "Toàn thời gian")
	la("phiếu cũ: hình thức toàn thời gian", m.loai_nv_tu_onboard("", "Toàn thời gian"), "Toàn thời gian")
	la("phiếu cũ: thời vụ", m.loai_nv_tu_onboard(None, "Thời vụ"), "Bán thời gian")
	la("không có gì", m.loai_nv_tu_onboard(None, None), "")
	dung("chấm công đọc chữ Toàn", m.loai_nv_tu_onboard("Theo tháng").lower().startswith("toàn"))
	dung("hai giá trị đều trong danh sách", {m.loai_nv_tu_onboard("Theo giờ"), m.loai_nv_tu_onboard("Theo tháng")} == set(m.LOAI_NV))


@ca("v750 nơi làm trên đề xuất khớp điểm làm theo tên, không phân biệt hoa thường, khoảng trắng")
def _diem_ten():
	la("khớp", m.diem_theo_ten("  quầy giả  MỘT ", DIEM), "d1")
	la("không khớp", m.diem_theo_ten("Quầy Giả Ba", DIEM), "")
	la("trống", m.diem_theo_ten("", DIEM), "")


@ca("v750 3A Quản lý bộ phận: thêm Quyền nhân sự đủ bốn nút trong đúng bộ phận, không đụng khối gốc")
def _ql_bp():
	tho = {"quyen": {"khac@vi-du.vn": {"duyet": 1, "xep_lich": 0, "bang_cong": 0, "nhan_vien": 0, "bo_phan": ["QUAY"]}}}
	goc = copy.deepcopy(tho)
	moi, doi, bao = m.them_quyen(tho, U, "ql_bo_phan", "BEP", "")
	dung("đổi", doi)
	la("quyền", moi["quyen"][U], {"duyet": 1, "xep_lich": 1, "bang_cong": 1, "nhan_vien": 1, "bo_phan": ["BEP"]})
	la("người khác giữ nguyên", moi["quyen"]["khac@vi-du.vn"], goc["quyen"]["khac@vi-du.vn"])
	la("khối gốc không đổi", tho, goc)
	dung("câu báo", "Quyền nhân sự" in bao)


@ca("v750 3A chỉ thêm, không bớt: người đã có bộ phận khác thì cộng thêm; đã có toàn tiệm thì giữ toàn tiệm; bấm lại không đổi")
def _chi_them():
	tho = {"quyen": {U: {"duyet": 1, "xep_lich": 0, "bang_cong": 0, "nhan_vien": 0, "bo_phan": ["QUAY"]}}}
	moi, doi, _b = m.them_quyen(tho, U, "ql_bo_phan", "BEP", "")
	la("cộng bộ phận", moi["quyen"][U]["bo_phan"], ["BEP", "QUAY"])
	tat = {"quyen": {U: {"duyet": 1, "xep_lich": 1, "bang_cong": 0, "nhan_vien": 0, "bo_phan": []}}}
	moi2, _d, _b = m.them_quyen(tat, U, "ql_bo_phan", "BEP", "")
	la("toàn tiệm giữ toàn tiệm", moi2["quyen"][U]["bo_phan"], [])
	moi3, doi3, bao3 = m.them_quyen(moi, U, "ql_bo_phan", "BEP", "")
	dung("lần hai không đổi", not doi3 and bao3 == "")
	la("lần hai giữ nguyên", moi3, moi)


@ca("v750 3A Quản lý nhân sự: Quyền nhân sự toàn tiệm; Nhân viên: không cấp gì")
def _ql_ns():
	moi, doi, _b = m.them_quyen({}, U, "ql_nhan_su", "BEP", "")
	dung("đổi", doi)
	la("toàn tiệm", moi["quyen"][U], {"duyet": 1, "xep_lich": 1, "bang_cong": 1, "nhan_vien": 1, "bo_phan": []})
	moi2, doi2, bao2 = m.them_quyen({"quyen": {}}, U, "nhan_vien", "BEP", "d1")
	dung("nhân viên không đổi", not doi2 and bao2 == "" and moi2 == {"quyen": {}})


@ca("v750 3A Quản lý điểm bán: điểm chưa có người phụ trách thì gán; đã có người khác thì KHÔNG đè và báo")
def _ql_diem():
	tho = {"diem": [{"ma": "d1", "ten": "Quầy Giả Một", "phu_trach": ""}, {"ma": "nvt", "ten": "Bếp Giả Hai", "phu_trach": "cu@vi-du.vn"}]}
	moi, doi, bao = m.them_quyen(tho, U, "ql_diem", "BEP", "d1")
	dung("gán", doi and moi["diem"][0]["phu_trach"] == U and "Quầy Giả Một" in bao)
	la("điểm kia giữ", moi["diem"][1]["phu_trach"], "cu@vi-du.vn")
	moi2, doi2, bao2 = m.them_quyen(tho, U, "ql_diem", "BEP", "nvt")
	dung("không đè", not doi2 and moi2["diem"][1]["phu_trach"] == "cu@vi-du.vn")
	dung("báo sửa ở Cài đặt chấm công", "Cài đặt chấm công" in bao2)
	_m3, doi3, bao3 = m.them_quyen(tho, U, "ql_diem", "BEP", "d9")
	dung("điểm lạ không ghi, có báo", not doi3 and bao3)
	la("khối gốc không đổi", tho["diem"][0]["phu_trach"], "")


@ca("v750 đề xuất ở bước nào thì mời được (2A): từ Kế toán duyệt trở đi, Nháp, Chờ duyệt, Trả lại thì không")
def _buoc_ob():
	from vagabond import onboard as ob
	la("ba bước", set(m.OB_MOI_DUOC), {ob.DA_DUYET, ob.DA_GUI, ob.PNS_DUYET})
	dung("không gồm chưa duyệt", not ({ob.NHAP, ob.CHO_DUYET, ob.TRA_LAI} & set(m.OB_MOI_DUOC)))


@ca("v750 nút Chấm công lớn đầu phân hệ Nhân sự chạy thật (hanh_vi/nut_cham_cong_750.js)")
def _nut():
	import re
	import subprocess
	from pathlib import Path
	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/nut_cham_cong_750.js"], cwd=goc, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 6)


@ca("Codex #686 dấu quyền: ghi đúng dòng trước, sau và điểm vừa nhận; hoàn lại trả đúng như trước khi mời")
def _dau_hoan():
	truoc = {"quyen": {U: {"duyet": 1, "xep_lich": 0, "bang_cong": 0, "nhan_vien": 0, "bo_phan": ["QUAY"]}}}
	sau, _d, _b = m.them_quyen(truoc, U, "ql_bo_phan", "BEP", "")
	dau = m.dau_quyen(truoc, sau, U, "")
	la("trước", dau["quyen_truoc"], truoc["quyen"][U])
	la("sau", dau["quyen_sau"], sau["quyen"][U])
	ve, doi, bao = m.hoan_quyen(sau, U, dau)
	dung("đổi", doi and "thu lại" in bao)
	la("về đúng như trước", ve, truoc)
	moi, _d, _b = m.them_quyen({}, U, "ql_nhan_su", "BEP", "")
	ve2, doi2, _b = m.hoan_quyen(moi, U, m.dau_quyen({}, moi, U, ""))
	dung("người chưa có quyền: xoá dòng", doi2 and U not in ve2["quyen"])


@ca("Codex #686 hoàn lại không đụng quyền người khác đã sửa sau lời mời; điểm chỉ bỏ khi vẫn là người này phụ trách")
def _hoan_an_toan():
	sau, _d, _b = m.them_quyen({}, U, "ql_bo_phan", "BEP", "")
	dau = m.dau_quyen({}, sau, U, "")
	sua = copy.deepcopy(sau)
	sua["quyen"][U]["bo_phan"] = ["BEP", "QUAY"]
	ve, doi, bao = m.hoan_quyen(sua, U, dau)
	dung("giữ nguyên, có báo", not doi and ve == sua and "giữ nguyên" in bao)
	tho = {"diem": [{"ma": "d1", "ten": "Quầy Giả Một", "phu_trach": ""}]}
	sau2, _d, _b = m.them_quyen(tho, U, "ql_diem", "BEP", "d1")
	dau2 = m.dau_quyen(tho, sau2, U, "d1")
	la("dấu có điểm", dau2["diem"], "d1")
	ve2, doi2, _b = m.hoan_quyen(sau2, U, dau2)
	dung("bỏ phụ trách", doi2 and ve2["diem"][0]["phu_trach"] == "")
	khac = copy.deepcopy(sau2)
	khac["diem"][0]["phu_trach"] = "khac@vi-du.vn"
	ve3, doi3, _b = m.hoan_quyen(khac, U, dau2)
	dung("người khác đã nhận điểm thì giữ", not doi3 and ve3["diem"][0]["phu_trach"] == "khac@vi-du.vn")
	da_co = {"diem": [{"ma": "d1", "ten": "Quầy Giả Một", "phu_trach": U}]}
	la("đã phụ trách từ trước: dấu không ghi điểm", m.dau_quyen(da_co, da_co, U, "d1")["diem"], "")
	la("dấu rỗng không đổi gì", m.hoan_quyen(sau, U, None)[:2], (sau, False))
