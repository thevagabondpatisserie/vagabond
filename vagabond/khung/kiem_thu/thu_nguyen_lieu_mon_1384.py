# -*- coding: utf-8 -*-
"""v1384 (anh Việt 02/01/2027): hãng chocolate, trái cây nói với khách nối từ công thức và đơn mua, không chắc thì
không nói. Dữ liệu giả cùng dạng."""

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()

from vagabond import nguyen_lieu_mon as N  # noqa: E402
from vagabond import tro_ly_tu_lieu_thuan as T  # noqa: E402

CHOC = ("N1", "Chocolate đen 70,5%, Dark chocolate")
CHERRY = ("N2", "Puree anh đào chua, Morello cherry puree")


@ca("v1384 hãng của dòng mua: ô Nhãn hiệu thắng chữ trong tên; không ghi hãng thì bỏ qua; lẫn hãng thì không nói")
def _hang():
	g = lambda ten="", hm="", chu="": N.hang_cua({"ten": ten, "hang_mua": hm, "chu": chu})  # noqa: E731
	la("trong tên", g("Dark Chocolate, Callebaut")[1:], ("Callebaut", "Bỉ"))
	la("trong tên hoá đơn", g("Dark chocolate", "Callebaut Socola đen 2.5kg")[1:], ("Callebaut", "Bỉ"))
	la("ô Nhãn hiệu thắng", g("Dark Chocolate, Callebaut", "", "Nhãn hiệu: Puratos")[1], None)
	la("không ghi hãng", g("Milk chocolate"), None)
	la("chữ gần giống không nhận nhầm", g("Cream cheese"), None)
	c, p, k = {"ten": "x, Callebaut"}, {"ten": "x, Puratos"}, {"ten": "x"}
	la("một hãng, có dòng không ghi", N.hang_chac([c, k, c])[1], "Callebaut")
	la("lẫn hãng khác", N.hang_chac([c, p]), None)
	la("lẫn hãng lạ ghi ở ô Nhãn hiệu", N.hang_chac([c, {"chu": "Nhãn hiệu: Hãng Lạ"}]), None)
	la("một dòng hai hãng", N.hang_chac([{"ten": "Puree Boiron, Ponthier"}]), None)
	la("chưa mua", N.hang_chac([]), None)


@ca("v1384 câu nguyên liệu: đúng bánh có mới nói, compound và rượu không tính, tối đa ba thứ, chocolate không chiếm chỗ trái cây")
def _cau():
	mua = {"N1": [{"ten": "a, Callebaut"}], "N2": [{"ten": "b", "chu": "Nhãn hiệu: Ponthier"}], "N3": [{"ten": "c, Callebaut"}],
		"N4": [{"ten": "d, Callebaut"}], "N5": [{"ten": "e, Andros"}], "N6": [{"ten": "f, Andros"}], "N7": [{"ten": "g, Andros"}]}
	la("hai thứ", N.cau_nguyen_lieu([CHERRY, CHOC], mua),
		"chocolate đen 70,5% của hãng Callebaut, Bỉ; anh đào chua của hãng Ponthier, Pháp")
	la("bánh không có chocolate thật", N.cau_nguyen_lieu([("N3", "Compound chocolate đen"), ("N6", "Rượu Cherry, Bols")], mua), "")
	nhieu = N.cau_nguyen_lieu([CHOC, ("N4", "Chocolate sữa"), CHERRY, ("N5", "Cherry đông lạnh nguyên trái"), ("N7", "Xoài xay nhuyễn")], mua)
	la("ba thứ, một chocolate", (nhieu.count(";"), nhieu.count("Callebaut")), (2, 1))
	dung("bỏ chữ của kho: " + nhieu, "đông lạnh" not in nhieu and "cherry của hãng Andros" in nhieu)


@ca("v1384 đi cây công thức: qua mọi tầng bán thành phẩm, vòng lặp không treo, món chưa có công thức thì rỗng")
def _cay():
	con = {"B": ["P1", "N2"], "P1": ["P2"], "P2": ["N1", "P1"], "N1": [], "N2": [], "C": []}
	la("lá", N.di_cay(["B", "C"], con), {"B": {"N1", "N2"}, "C": set()})


@ca("v1384 tư liệu cho trợ lý: bánh có nguyên liệu thật thì ghi kèm, bánh không có thì dòng như cũ")
def _tu_lieu():
	m = {"ma": "B", "ten": "Bánh thử", "gia": 1000, "nhom": "Bánh", "mo_ta": "Mô tả"}
	cu = T.dong_mon([m])
	la("không có", T.dong_mon([dict(m, nguyen_lieu="")]), cu)
	la("có", T.dong_mon([dict(m, nguyen_lieu="chocolate của hãng Callebaut, Bỉ")]), cu + " Nguyên liệu thật: chocolate của hãng Callebaut, Bỉ.")
