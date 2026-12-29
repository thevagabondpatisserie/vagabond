# -*- coding: utf-8 -*-
"""v1187: phiếu trả trước và hồ sơ thanh toán là MỘT màn (kế toán báo lần hai 29/12/2026).

Lần trước (v837) vẽ hai màn giống nhau bằng hai mã, nên màn hồ sơ có thêm việc gì thì
phiếu trả trước không có theo. Ca giữ: phép thuần của cửa mới, và phép kiểm máy: mọi
khối của màn hồ sơ phải hiện cả ở phiếu trả trước, trừ danh sách ngoại lệ có lý do.
Thao tác thật trên màn: hanh_vi/go_hoa_don_830.js. Sổ cái thật: kiem_that cùng tên.
"""

import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

BEP = Path(__file__).resolve().parents[2] / "public" / "js" / "bep"


@ca("v1187 dấu duyệt: đổi số tiền, nhà cung cấp hay bất kỳ ô nào của tài khoản nhận thì dấu khác; cùng nội dung thì dấu giống")
def _dau():
	from vagabond.phieu_tra_truoc_app import dau_duyet

	tk = {"ma": "BA-1", "ten": "NCC GIA", "so_tk": "0000111122", "ngan_hang": "MB"}
	goc = dau_duyet(3650000, "NCC-GIA", tk)
	la("đọc lại cùng nội dung", dau_duyet(3650000.0, "NCC-GIA", dict(tk)), goc)
	khac = [dau_duyet(3650001, "NCC-GIA", tk), dau_duyet(3650000, "NCC-KHAC", tk), dau_duyet(3650000, "NCC-GIA", None)] + \
		[dau_duyet(3650000, "NCC-GIA", dict(tk, **{k: "khac"})) for k in tk]
	la("bảy cách đổi ra bảy dấu khác nhau", len(set(khac + [goc])), 8)


@ca("v1187 đổi tài khoản chi: câu Nguồn tiền trong diễn giải theo tài khoản mới, phần khác giữ nguyên")
def _nguon():
	from vagabond.phieu_tra_truoc_app import doi_nguon_tien

	la("có ghi chú phía sau", doi_nguon_tien("Trả trước đơn X. Nguồn tiền: MB chính. Ghi chú người lập: Gấp. Nhận sớm.", "Thấu chi"),
		"Trả trước đơn X. Nguồn tiền: Thấu chi. Ghi chú người lập: Gấp. Nhận sớm.")
	la("tên cũ có dấu chấm", doi_nguon_tien("Nguồn tiền: TK. 1 - MB.", "Thấu chi"), "Nguồn tiền: Thấu chi.")
	la("tên mới có ký tự đặc biệt", doi_nguon_tien("Nguồn tiền: A.", r"B\1 (x)"), r"Nguồn tiền: B\1 (x).")
	la("phiếu cũ không có câu này", doi_nguon_tien("Trả trước", "B"), "Trả trước")


@ca("v1187 khi nào không cho đổi: đã ghi sổ, đã huỷ, đang trong lô; còn lại thì được")
def _chan():
	from vagabond.phieu_tra_truoc_app import vi_sao_khong_doi as v

	la("phiếu chờ duyệt", v(0, 0), "")
	dung("đã ghi sổ", "đã ghi sổ" in v(1, 0))
	dung("huỷ sau ghi sổ và huỷ bản nháp", "đã huỷ" in v(2, 0) and "đã huỷ" in v(0, 1))
	dung("trong lô", "LC-GIA" in v(0, 0, "LC-GIA"))


@ca("v1187 chuỗi duyệt: đổi tài khoản nhận sau khi duyệt chi thì chữ ký giám đốc cũ mất, kế toán giữ; duyệt lại thì hiện người ký mới")
def _chuoi():
	from vagabond import duyet_chi as dc

	v = lambda b, ai, luc: {"content": b, "owner": ai, "creation": luc}
	vet = [v(dc.TT_CHO_FIN, "lap@gia", "2026-12-10 09:00:00"), v(dc.TT_CHO_GD, "kt@gia", "2026-12-10 10:00:00"),
		v(dc.TT_DA_DUYET_CHI, "gd@gia", "2026-12-10 15:00:00"), v(dc.TT_CHO_GD, "kt2@gia", "2026-12-11 08:00:00")]
	doc = lambda: [(x["ma"], x["xong"], x["ai"]) for x in dc.dung_chuoi_duyet(vet, "Lập", "2026-12-10", "", None, False)][1:3]
	la("chờ ký lại", doc(), [("fin", 1, "kt@gia"), ("gd", 0, "")])
	vet.append(v(dc.TT_DA_DUYET_CHI, "gd2@gia", "2026-12-11 09:00:00"))
	la("đã ký lại", doc(), [("fin", 1, "kt@gia"), ("gd", 1, "gd2@gia")])


def _than(tep, ten):
	s = (BEP / tep).read_text(encoding="utf-8")
	return re.search(r"\n(?:async )?function %s\([^)]*\) ?\{.*?\n\}" % ten, s, re.S).group(0)


@ca("v1187 máy giữ một màn: chỗ rẽ riêng cho phiếu trả trước trong màn hồ sơ chỉ gồm các việc đã khai lý do")
def _mot_man():
	than = _than("19-ho-so-tt.js", "scrHoSoTTView")
	# Việc của hồ sơ mà phiếu trả trước không có. Thêm một dòng ở đây là quyết định có lý do.
	ngoai_le = {
		"suatk": "QT-31: tài khoản nhận chọn từ danh mục, không gõ tay",
		"guithu": "Thư báo nhà cung cấp chưa có mẫu cho khoản trả trước", "xemthu": "như guithu",
		"xuatbo": "Bản in phiếu chi đã đủ chữ ký và chứng từ",
	}
	an = set()
	for doan in re.findall(r"!laPC[^\n]*(?:\n[^\n]*){0,24}", than):
		an |= set(re.findall(r'data-hsv="([a-z_]+)"', doan.split("var nut = [];")[0]))
	thua = sorted(k for k in an if k in ("dinhunc", "chontkchi", "chontk", "noidungck"))
	la("bốn việc kế toán cần không bị giấu khỏi phiếu trả trước", thua, [])
	dung("ngoại lệ vẫn còn thật", all('data-hsv="%s"' % k in than or k == "xemthu" for k in ngoai_le))
	pay = _than("04-tao-phieu.js", "scrPayView")
	dung("màn phiếu chi giao phiếu trả trước cho màn hồ sơ", "return scrHoSoTTView(name, cuaDoc, ho)" in pay)
	tat = (BEP / "04-tao-phieu.js").read_text(encoding="utf-8")
	la("không còn bộ vẽ riêng", [x for x in ("pvTheTraTruoc", "pvChuoiDuyet", "pvLuuUnc", "PV_MAU") if x in tat], [])
