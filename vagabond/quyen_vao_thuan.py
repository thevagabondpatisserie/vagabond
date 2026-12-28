"""Quyết định cửa đọc B2a, nhập được không có Frappe."""
from vagabond.quyen_bo_phan_thuan import tinh_de_xuat, VAI_BAO_VE

O_THU_DUOC = frozenset(('HOMNAY', 'CRMGOI', 'CRMNHOM', 'CRMDY', 'CRMCD',
                       'CRMHQ', 'CRMZL', 'MAUZL', 'QCMETA', 'GRABLAI', 'GIAMGIA', 'MONDK'))


def quyet_dinh(ma_o, nguoi, dong, kiem_nhiem=(), ngoai_le=()):
    return ma_o in O_THU_DUOC and ma_o in tinh_de_xuat(nguoi, dong, kiem_nhiem, ngoai_le)
