"""Mẩu B: chạy override thật với thân core v16 đã đối chiếu."""
import ast
import json
import sys
import types
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_thu.nen import ca
from vagabond import quyen_cap_ban_dau as q

# Cùng bộ giả User như ca v900; không sửa nền của các ca khác.
for ten in ('frappe.core', 'frappe.core.doctype', 'frappe.core.doctype.user', 'frappe.core.doctype.user.user'):
    if ten not in sys.modules:
        sys.modules[ten] = types.ModuleType(ten)
if not hasattr(sys.modules['frappe.core.doctype.user.user'], 'User'):
    sys.modules['frappe.core.doctype.user.user'].User = type('User', (object,), {})
if not hasattr(frappe.utils, 'get_url'):
    frappe.utils.get_url = lambda *a, **kw: 'https://vagabond.test'

GOC = Path(__file__).resolve().parents[2]


@contextmanager
def trang_thai(bat):
    @contextmanager
    def khoa():
        yield bat
    from vagabond import quyen_hieu_luc as h
    with patch.object(h, 'da_ngung_cap_bu', return_value=bat), patch.object(q, 'khoa', khoa), patch.object(frappe.local, '_vgb_cap_khoa', True, create=True):
        yield


def lop():
    import textwrap
    core=json.loads(Path(__file__).with_name('mau_user_v16_1132.json').read_text())
    ns={'frappe':frappe, 'STANDARD_USERS':('Administrator','Guest')}
    exec('class Base:\n'+ '\n'.join(textwrap.indent(s,'    ') for s in core.values()),ns)
    tree=ast.parse((GOC/'nhan_su.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='NguoiDung')
    method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='populate_role_profile_roles')
    exec('class User(Base):\n'+textwrap.indent(ast.unparse(method),'    '),ns)
    class Doc(ns['User']):
        def __init__(self,new=False):
            self.name='nguoi-thu@example.invalid';self.new=new;self.role_profile_name='Mẫu thử'
            self.role_profiles=[SimpleNamespace(role_profile='Mẫu thử')];self.roles=[];self.pending=1
        def get(self,k):return self.pending if k==q.TRUONG else getattr(self,k,None)
        def set(self,k,v):
            if k==q.TRUONG:self.pending=v
            else:setattr(self,k,v)
        def is_new(self):return self.new
        def get_doc_before_save(self):return None
        def has_value_changed(self,k):return False
        def append_roles(self,*roles):self.roles += [SimpleNamespace(role=r) for r in roles if r not in {x.role for x in self.roles}]
    return Doc


@ca('B3b User.save: trước bật giống core; sau bật giữ vai gỡ và vai ngoài profile')
def user_save():
    D=lop();old=D();old.roles=[SimpleNamespace(role='Vai bị gỡ')]
    profile=SimpleNamespace(roles=[SimpleNamespace(role='Vai bị gỡ')])
    with patch.object(frappe,'STANDARD_USERS',('Administrator','Guest'),create=True), patch.object(frappe,'get_doc',return_value=old), patch.object(frappe,'get_cached_doc',return_value=profile,create=True):
        for bat in (False,True):
            u=D();u.roles=[SimpleNamespace(role='Vai riêng')]
            with trang_thai(bat):
                u.move_role_profile_name_to_role_profiles();u.populate_role_profile_roles();u.sync_role_profile_name()
            assert {r.role for r in u.roles}==({'Vai riêng'} if bat else {'Vai bị gỡ'})
            assert u.pending==0
        u=D();u.role_profiles=[SimpleNamespace(role_profile='Mẫu khác')]
        with trang_thai(True):u.populate_role_profile_roles()
        assert {r.role for r in u.roles}=={'Vai bị gỡ'}
        u=D(new=True)
        with trang_thai(True):u.populate_role_profile_roles()
        assert u.pending==1 and {r.role for r in u.roles}=={'Vai bị gỡ'}
        u=D();u.name='Guest'
        with trang_thai(True):u.populate_role_profile_roles()
        assert u.role_profiles==[]


@ca('B3b helper migrate bị chặn cả gọi trực tiếp; chưa bật vẫn gọi thân cũ')
def helpers():
    from vagabond import vai_cua_hang as v
    with trang_thai(True), patch.object(frappe,'get_doc',side_effect=AssertionError('đã ghi')), patch.object(frappe.db,'exists',side_effect=AssertionError('đã đọc profile')), patch.object(frappe,'get_all',side_effect=AssertionError('đã đọc User')):
        assert v._gan_vao_ho_so({'ho_so':'Mẫu thử'})==[]
        assert v._luu_lai_nguoi_dung()==[]
    calls=[]
    @q.dung_cap_bu
    def f():calls.append(1);return ['cũ']
    with trang_thai(True):assert f()==[]
    with trang_thai(False):assert f()==['cũ']
    assert calls==[1]


@ca('B3b cấp ban đầu chỉ một lần; người cũ chưa có gói được báo, không chặn duyệt')
def mot_lan():
    from vagabond import nguoi_dung as nd
    pending=[1];calls=[]
    @q.cap_mot_lan
    def f(email,bp):calls.append(email);return 'bep','đã xếp'
    with trang_thai(True), patch.object(frappe.db,'exists',return_value=True), patch.object(frappe.db,'get_value',side_effect=lambda *a,**kw:pending[0]), patch.object(q,'huy_dau',side_effect=lambda u:pending.__setitem__(0,0)), patch.object(nd,'_goi_da_luu',return_value=[]), patch.object(nd,'_vai_cua',return_value=set()):
        assert f('thu@example.invalid','Bếp thử')[0]=='bep'
        assert f('thu@example.invalid','Bếp thử')==('',q.CAU)
        assert len(calls)==1


@ca('B3b khóa có hạn, current read sau khóa, nhả cuối giao dịch; hết hạn không cấp')
def khoa():
    from vagabond import quyen_hieu_luc as h
    callbacks=[];queries=[]
    def sql(s,*a):queries.append(s);return [[1]] if 'get_lock' in s else []
    with patch.object(h,'_the_he_lich_su',return_value=None), patch.object(frappe.local,'_vgb_cap_khoa',False,create=True), patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',sql), patch.object(frappe.db,'after_commit',SimpleNamespace(add=callbacks.append),create=True), patch.object(frappe.db,'after_rollback',SimpleNamespace(add=lambda f:None),create=True):
        with q.khoa() as stop:assert not stop
        assert 'get_lock' in queries[0] and 'for update' in queries[1]
        assert len(queries)==2
        callbacks[0]();assert 'release_lock' in queries[-1]
    with patch.object(frappe.local,'_vgb_cap_khoa',False,create=True),patch.object(frappe.db,'sql',return_value=[[0]]),patch.object(h,'da_ngung_cap_bu',side_effect=AssertionError('đọc trước khóa')):
        with q.khoa() as stop:assert stop


def quet():
    import re
    found=[]
    for p in sorted(GOC.rglob('*.py')):
        if set(p.relative_to(GOC).parts) & {'kiem_thu','kiem_that'}:continue
        for line in p.read_text().splitlines():
            if re.search(r'add_roles|remove_roles|append_roles|_dat_vai|Has Role|role_profile|append\(.roles|set\(.roles|\.roles\s*=',line) and not line.lstrip().startswith('#'):
                found.append([str(p.relative_to(GOC)),line.strip()])
    return found


@ca('B3b mọi chỗ chạm vai/profile phải nằm trong danh sách đã rà')
def quet_nguon():
    manifest=json.loads(Path(__file__).with_name('cua_cap_vai_1132.json').read_text())
    assert quet()==[r['ma'] for r in manifest]
    assert all(r['ly_do'] for r in manifest)


@ca('B3b chưa bật: hàm xếp gói đối chiếu mẫu v1131 cùng dữ liệu và lỗi')
def nen_cu():
    from vagabond.khung.kiem_thu import thu_goi_theo_bo_phan_900 as v900
    nd=v900.nd
    raw=json.loads(Path(__file__).with_name('mau_xep_goi_1131.json').read_text())['ham']
    for opts in ({},{'da_luu':['bep']},{'co_user':False},{'loi_dat':True}):
        results=[]
        for moi in (False,True):
            with v900._Gia(**opts) as g:
                ns=dict(nd.__dict__);exec(raw,ns)
                fn=nd.xep_goi_nguoi_moi if moi else ns['xep_goi_nguoi_moi']
                result=fn(v900.E,'Sales - TV')
                results.append((result,g.goi_dat,g.vai,g.co,g.lui))
        assert results[0]==results[1]


@ca('B3b Role Profile.update_all_users lõi v16 lưu User không trả lại vai')
def profile_push():
    D=lop();u=D();old=D();old.roles=[]
    u.roles=[SimpleNamespace(role='Vai riêng')]
    u.save=lambda:u.populate_role_profile_roles()
    reads=[]
    def doc(*a,**kw):
        reads.append(kw)
        return old if len(reads)>1 else u
    with trang_thai(True),patch.object(frappe,'STANDARD_USERS',('Administrator','Guest'),create=True),patch.object(frappe,'get_all',return_value=[u.name]),patch.object(frappe,'get_doc',doc):
        u.update_all_users()
    assert {r.role for r in u.roles}=={'Vai riêng'}
    assert reads==[{}, {}]


@ca('B3b chưa migrate vé thì không được bật chính sách')
def schema():
    from vagabond.khung.kiem_thu.thu_quyen_hieu_luc_1132 import may
    with may() as (h,s,c,r,n):
        p=h.xem_truoc()
        with patch.object(frappe,'get_meta',return_value=SimpleNamespace(has_field=lambda f:False)):
            try:h.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
            except Exception as e:assert 'cấu trúc' in str(e)
            else:raise AssertionError('bật trước migrate')
        assert not s['events']


@ca('B3c User.save và cấp ban đầu không lấy khóa toàn cục')
def khong_khoa_user():
    with patch.object(q,'khoa',side_effect=AssertionError('khóa toàn cục')):
        # trang_thai của hai ca tự patch khoa; chặn ở SQL để không che lỗi.
        with patch.object(frappe.db,'sql',side_effect=AssertionError('SQL khóa')):
            user_save()
            mot_lan()


@ca('B3c cấp một lần chỉ khóa dòng User, không khóa chung khi dấu đã bật')
def cap_khong_khoa():
    from vagabond import quyen_hieu_luc as h, nguoi_dung as nd
    @q.cap_mot_lan
    def fn(u,b):return 'bep','đã cấp'
    with patch.object(h,'da_ngung_cap_bu',return_value=True), patch.object(q,'khoa',side_effect=AssertionError('khóa chung')), patch.object(frappe.db,'exists',return_value=True), patch.object(frappe.db,'get_value',return_value=1) as get, patch.object(q,'huy_dau'), patch.object(nd,'_goi_da_luu',return_value=[]):
        assert fn('thu@example.invalid','Bếp')[0]=='bep'
        assert get.call_args.kwargs['for_update']


@ca('B3c User.save dùng bản trước validate, không đọc DB lại khi đã có')
def ban_truoc_validate():
    D=lop();old=D();u=D();u.pending=1
    with patch.object(frappe,'STANDARD_USERS',('Administrator','Guest'),create=True), patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc lại User')), trang_thai(True):
        u.get_doc_before_save=lambda:old
        u.populate_role_profile_roles()
        assert u.pending==old.pending and not u.roles


@ca('PR 1125 đổi email lời mời: đã ngừng cấp bù vẫn thu gói và tắt tài khoản mời nhầm')
def doi_email_moi_nham():
    from vagabond import ho_so_nhan_su as hs, nguoi_dung as nd, moi_nhan_vien as mnv
    CU, MOI = 'nham@example.invalid', 'dung@example.invalid'
    for bat in (False, True):
        vai = {CU: {'All', 'Guest', 'Sales User'}, MOI: {'All', 'Guest'}}
        ghi = []

        def thu(email):
            vai[email].discard('Sales User')
            return 'Gỡ gói'
        doc = SimpleNamespace(name='HS-THU', bo_phan='Quầy thử', get=lambda k: '')
        with trang_thai(bat), patch.object(nd, 'thu_goi_tu_dong', thu), patch.object(hs, '_xep_goi', return_value=''), \
                patch.object(hs, '_ghi_nk'), patch.object(mnv, 'chuyen_quyen', return_value=''), \
                patch.object(frappe, 'get_roles', lambda u=None: list(vai[u]), create=True), \
                patch.object(frappe.db, 'exists', return_value=None, create=True), \
                patch.object(frappe.db, 'set_value', lambda *a, **k: ghi.append(a), create=True):
            hs._chuyen_tai_khoan(doc, CU, 1, MOI, {})
        assert 'Sales User' not in vai[CU], bat
        assert ('User', CU, 'enabled', 0) in ghi, bat
