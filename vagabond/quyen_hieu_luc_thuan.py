"""Ảnh chụp quyền B3a; không phụ thuộc Frappe hoặc requests."""
import hashlib
import json
from copy import deepcopy

from vagabond.quyen_bo_phan_thuan import VAI_BAO_VE, tinh_de_xuat

LUOC_DO = 1


def chuan(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def ma_xem(value):
    """So toàn bộ đầu vào, không chỉ số người thêm/bớt."""
    return hashlib.sha256(chuan(value).encode('utf-8')).hexdigest()


def chup(nguoi, dong, phan_cong, pham_vi, phien_ban):
    """Creation của User là một phần danh tính, không dùng lại quyền theo email."""
    scope = sorted(set(pham_vi))
    if not scope or not all(isinstance(o, str) and o for o in scope):
        raise ValueError('Phạm vi áp dụng chưa đúng.')
    users = {}
    for row in nguoi:
        n = deepcopy(row)
        u = n['user']
        if u in users or not n.get('creation'):
            raise ValueError('Danh tính tài khoản chưa đủ hoặc bị trùng.')
        pc = phan_cong.get(u, {})
        allowed = tinh_de_xuat(n, dong, pc.get('kiem_nhiem', ()), pc.get('ngoai_le', ()))
        users[u] = {'creation': str(n['creation']), 'o': sorted(set(allowed) & set(scope)),
                    'bao_ve': bool(set(n.get('vai', ())) & VAI_BAO_VE)}
    content = {'luoc_do': LUOC_DO, 'phien_ban': int(phien_ban), 'pham_vi': scope,
               'nguoi': users, 'nguon': {'nguoi': deepcopy(nguoi), 'dong': deepcopy(dong),
                                        'phan_cong': deepcopy(phan_cong)}}
    return {'noi_dung': content, 'dau': ma_xem(content)}


def doc_chup(value, dau):
    obj = json.loads(value) if isinstance(value, str) else deepcopy(value)
    if not isinstance(obj, dict) or obj.get('luoc_do') != LUOC_DO or ma_xem(obj) != dau:
        raise ValueError('Không đọc được bản quyền đã áp dụng.')
    if not isinstance(obj.get('pham_vi'), list) or not obj['pham_vi'] or len(set(obj['pham_vi'])) != len(obj['pham_vi']):
        raise ValueError('Phạm vi bản quyền bị hỏng.')
    if not isinstance(obj.get('nguoi'), dict) or not isinstance(obj.get('nguon'), dict):
        raise ValueError('Danh sách bản quyền bị hỏng.')
    for u, n in obj['nguoi'].items():
        if not isinstance(u, str) or not isinstance(n, dict) or not n.get('creation'):
            raise ValueError('Danh tính bản quyền bị hỏng.')
        if not isinstance(n.get('o'), list) or not set(n['o']) <= set(obj['pham_vi']):
            raise ValueError('Quyền vượt phạm vi bản đã áp dụng.')
    return obj


def giu_cu(user, vai):
    return user == 'Administrator' or bool(set(vai) & VAI_BAO_VE)


def duoc_doc(snapshot, ma_o, user, creation, vai=(), enabled=True):
    """None là đi cửa cũ; True chỉ cho đọc, không đại diện quyền thao tác."""
    if not enabled:
        return False
    if giu_cu(user, vai):
        return None
    if ma_o not in snapshot['pham_vi']:
        return None
    if not enabled or user in ('Guest', '', None):
        return False
    n = snapshot['nguoi'].get(user)
    if not n or n.get('bao_ve') or str(creation) != n['creation']:
        return None
    return ma_o in n['o']


def doi_nguoi(hien_nay, de_xuat, pham_vi):
    scope = set(pham_vi)
    return {'them': sorted((set(de_xuat) - set(hien_nay)) & scope),
            'bot': sorted((set(hien_nay) - set(de_xuat)) & scope),
            'chua_them': sorted((set(de_xuat) - set(hien_nay)) - scope),
            'chua_bot': sorted((set(hien_nay) - set(de_xuat)) - scope)}


def kiem_xem_truoc(da_xem, tinh_lai, ban, the_he):
    if str(ban) != str(tinh_lai['phien_ban']) or int(the_he) != tinh_lai['the_he']:
        raise ValueError('Phiên bản đã đổi. Xem lại trước khi áp dụng.')
    if da_xem != ma_xem(tinh_lai):
        raise ValueError('Phân công hoặc quyền đã đổi. Xem lại trước khi áp dụng.')


def co_trai_profile(da_tung_bat, moi, profile_cu, profile_moi, quan_tri):
    if not da_tung_bat or moi:
        return True
    return bool(quan_tri and set(profile_cu) != set(profile_moi))
