"""v1104: chuyển số hai lần trên mùa giả; không đọc hay sửa mùa ngoài ca."""
from unittest.mock import patch

import frappe

from vagabond import mua_vu as mv
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la, singles_rieng


def _vet_ngoai_ca(ten):
    # Chỉ tổng hợp, không lấy nội dung bản ghi thật.
    return frappe.db.sql("""select count(*), max(modified), sum(ifnull(sx_dau_mua,0)),
        sum(ifnull(san_xuat,0)), sum(ifnull(nha_in_giao,0)), sum(ifnull(co_the_ban,0))
        from `tabVagabond Mua Vu Dong` where parent not in %s""", (tuple(ten),))


def _mua(ten, ngay=0):
    d = frappe.get_doc({"doctype": mv.DT, "ten_mua": ten, "tinh_trang": "Da dong",
        "tu_ngay": "2026-12-01", "den_ngay": "2026-12-31",
        "dong": [{"ma_hang": "HOP-THU-1099", "ten_banh": "Hộp thử", "sx_dau_mua": 500, "nha_in_giao": 0},
                 {"ma_hang": "RUOT-THU-1099", "ten_banh": "Ruột thử", "sx_dau_mua": 5000, "nha_in_giao": 0}],
        "san_luong": [{"ngay": "2026-12-02", "ma_hang": "HOP-THU-1099", "so_luong": ngay}] if ngay else []})
    d.insert(ignore_permissions=True)
    _DA_TAO.append((mv.DT, d.name))
    return d


@ca("v1104 bench: sx_dau_mua 500, khai hộp, chuyển hai lần vẫn 500; giữ sổ ngày và mùa ngoài ca")
def _chuyen_hai_lan():
    ten = "Mùa thử 1099 " + frappe.generate_hash(length=10)
    for ngay in (0, 75):
        d = _mua(ten + str(ngay), ngay)
        ngoai = _vet_ngoai_ca([d.name])
        d.append("dinh_muc", {"ma_hop": "HOP-THU-1099", "ma_banh": "RUOT-THU-1099", "so_luong": 1})
        d.save(ignore_permissions=True)
        doc_goc = frappe.get_doc
        da_doc = []

        def doc_rieng(dt, *a, **kw):
            if dt == mv.DT:
                dung("chỉ đọc mùa của ca", bool(a) and a[0] == d.name)
                if not a or a[0] != d.name:
                    raise AssertionError("Không được đọc mùa ngoài ca")
                da_doc.append(a[0])
            return doc_goc(dt, *a, **kw)

        with patch.object(frappe, "get_doc", doc_rieng):
            mv.chuyen_so_nha_in(mua=[])
            la("danh sách rỗng không đọc mùa", da_doc, [])
            for _ in range(2):
                mv.mo_so_san_luong_ngay(mua=[d.name])
                mv.chuyen_so_nha_in(mua=[d.name])
                d.reload()
                la("tổng nguồn", mv.nguon_cung(d.dong[0].san_xuat, d.dong[0].nha_in_giao), 500 + ngay)
                la("số còn bán", d.dong[0].co_the_ban, 500 + ngay)
                la("giữ số 0 nhà in", d.dong[0].nha_in_giao, 0)
                la("giữ số bếp đầu mùa", d.dong[0].sx_dau_mua, 500)
                la("giữ nguyên sản lượng theo ngày", sum(x.so_luong for x in d.san_luong), ngay)
            d.set("dinh_muc", [])
            d.save(ignore_permissions=True)
            mv.chuyen_so_nha_in(mua=[d.name])
            d.reload()
            la("xoá định mức không đổi nguồn", d.dong[0].co_the_ban, 500 + ngay)
        la("dấu tổng hợp mọi dòng ngoài ca giữ nguyên", _vet_ngoai_ca([d.name]), ngoai)


@ca("v1104 bench: cập nhật giữ cài đặt 0, trống và Stop trong Singles cách ly")
def _cai_dat():
    from vagabond.patches.dong_bo_cau_truc import gieo_cai_dat_con_thieu

    cac = [
        ("Buying Settings", "maintain_same_rate", 1),
        ("Buying Settings", "maintain_same_rate_action", "Stop"),
        ("Buying Settings", "role_to_override_stop_action", ""),
        ("Buying Settings", "set_landed_cost_based_on_purchase_invoice_rate", 0),
        ("Stock Settings", "over_delivery_receipt_allowance", 0),
        ("Accounts Settings", "over_billing_allowance", 0),
        ("Accounts Settings", "role_allowed_to_over_bill", ""),
    ]
    with singles_rieng("Buying Settings", "Stock Settings", "Accounts Settings"):
        for dt, o, gt in cac:
            frappe.db.set_single_value(dt, o, gt)
        for _ in range(2):
            gieo_cai_dat_con_thieu()
        for dt, o, gt in cac:
            r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (dt, o))
            la("giữ " + dt + "." + o, str(r[0][0]), str(gt))
