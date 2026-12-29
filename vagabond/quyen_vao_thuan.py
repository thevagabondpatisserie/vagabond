"""Quyết định cửa đọc B2a, nhập được không có Frappe."""
from vagabond.quyen_bo_phan_thuan import tinh_de_xuat, VAI_BAO_VE

PHAM_VI_SU_CO_B3A = frozenset(('HOMNAY', 'CRMGOI', 'CRMNHOM', 'CRMDY', 'CRMCD',
                       'CRMHQ', 'CRMZL', 'MAUZL', 'QCMETA', 'GRABLAI', 'GIAMGIA', 'MONDK'))

# Phạm vi sự cố không rõ dấu luôn cố định ở bản B3a ban đầu.
O_THU_DUOC = PHAM_VI_SU_CO_B3A | frozenset((
    'CDWEB',
    'CDZRDS',
    'NHAPSK',
    'CDSE',
    'CDTL',
    'CDKHO',
    'CDCN',
    'CDHT',
    'CDQQ',
    'CDMU',
    'CDMI',
    'CDSP',
    'CDTK',
    'CDPT',
    'CDKS',
    'BGDB',
    'CDDB',
    'CDTDH',
    'NSBD',
    'NSBAO',
    'NSQ',
    'NSCDC',
    'NSBC',
    'NSCV',
    'NSXL',
    'NSDY',
    'NSCD',
    'NSMOI',
    'NSNV',
    'KPICD',
    'KPI',
    'TD',
    'PO',
    'KHMUA',
    'GOMMUA',
    'TIEC',
    'DXCT',
    'CTBOM',
    'BILLBEP',
    'INGIAY',
    'KHSX',
    'STOCK', 'TONCHANG', 'XKSI', 'XKTRA', 'XKD', 'XKPV', 'XKNB', 'XKH', 'NBANH', 'NHANDC',
    'EVSAP', 'EVT', 'QLDT', 'DDT', 'TQV', 'DATBAN', 'BTM', 'KM', 'GMBQR',
    'KH', 'KSK', 'VD', 'CPX', 'OTP', 'TDW', 'DGQ', 'KBM',
    'BCSANG', 'BCHUB', 'BC:BC03', 'BC:BC04', 'BC:BC05', 'BC:BC08', 'BC:BC07',
    'BSI', 'BSIKH', 'HDG', 'DSCK', 'DSCOD', 'PHIAPP', 'CBTT', 'PHHUY', 'BGIA', 'TRUKHO', 'CP242', 'DSMETA', 'BNTM', 'NQ', 'CN', 'CNPT', 'SOTANG', 'DUYETTANG', 'DCM', 'HDMUA', 'DSTTNB', 'APPTT', 'DUCHI', 'DSVN', 'HT', 'BT', 'SKCHO', 'GVT', 'BGSI', 'TS', 'NCC', 'GHDSI', 'SODU',
    'DM:DMSP', 'DM:DMNSP', 'DM:DMDVT', 'DM:DMQD', 'DM:DMKHO', 'DM:DMBOM',
    'DM:DMNCC', 'DM:DMNNCC', 'DM:DMGIA', 'DM:DMKH', 'DM:DMNKH', 'DM:DMPT',
    'DM:DMNH', 'DM:DMTK', 'DM:DMTHUE', 'DM:DMTHUEM'))


def pham_vi_su_co(dau):
    return list(dau.get('pham_vi') or sorted(PHAM_VI_SU_CO_B3A))



def quyet_dinh(ma_o, nguoi, dong, kiem_nhiem=(), ngoai_le=()):
    return ma_o in O_THU_DUOC and ma_o in tinh_de_xuat(nguoi, dong, kiem_nhiem, ngoai_le)
