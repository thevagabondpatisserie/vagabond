"""Cửa đọc sản phẩm DSVN, HT, BT và SKCHO; nền có dòng, không ghi bù."""
import copy
import json
import types
from contextlib import ExitStack, contextmanager
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import doi_soat_vendor as vd, ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan, khop
from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that


def nen_cu(mod, *ten):
    source = json.loads(Path(__file__).with_name('mau_b2b_bon_o.json').read_text())[mod.__name__.split('.')[-1]]
    old = types.ModuleType('nen_bon_o')
    old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(source[t] for t in ten), old.__dict__)
    return old


@contextmanager
def du_lieu_dsvn(mod=vd):
    rows = [Dong(name='NGUON-THU-'+k, company='CT-THU-'+k, nhom='Tiền bán', vendor='Nguồn thử',
                 trang_thai='Đã nhận', trang_thai_tien='Chưa thấy tiền về', so_chua_noi=1, thuc_nhan=t,
                 den_ngay='2026-12-01', du_lieu='{}', dong=[], tep='/private/files/thu.pdf',
                 thu='THU-'+k, tai_khoan='TK-GIA-THU', so_dong=1) for k,t in [('A',100),('B',200)]]
    calls=[]
    def read(dt, **kw):
        calls.append((dt,copy.deepcopy(kw)))
        if dt == vd.DT_NGUON:
            return [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters'))]
        if dt == vd.DT_DONG:
            return [Dong(name='DONG-THU',nguon='NGUON-THU-A', company='CT-THU-A', thuc_nhan=100)]
        return []
    def value(dt,name,field,**kw):
        calls.append(('value',dt,name,field))
        if dt == 'File':
            assert name=={'file_url':'/private/files/thu.pdf','attached_to_doctype':vd.DT_NGUON,'attached_to_name':'NGUON-THU-A'}
            return 'F-THU'
        if dt == vd.DT_NGUON:
            r=next((r for r in rows if r.name==name),None)
            return (Dong({k:r.get(k) for k in field}) if isinstance(field,list) else r.get(field)) if r else None
        return 'CT-THU-A' if name == 'THU-A' and field == 'company' else None
    def doc(dt,name):
        calls.append(('doc',dt,name))
        return copy.deepcopy(next(r for r in rows if r.name==name))
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=value))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=doc))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.dict(mod.__dict__, {
            '_cong_ty_xem':lambda:['CT-THU-A','CT-THU-B'], '_chan_cong_ty':lambda ct:None,
            '_tong_duy_nhat':lambda ns,*args:sum(r.thuc_nhan for r in rows if r.name in ns),
            '_buoc_ct':lambda n:{}, '_can_cu':lambda n:{'name':n.thu}, '_phi_vuot_ct':lambda d:None,
        }))
        yield calls


@ca('B2b DSVN: thu mọi cửa trước dữ liệu, thêm chỉ đọc đúng công ty, giữ cửa ghi')
def dsvn_cua():
    reads=[(vd.ds,{}),(vd.chi_tiet,{'name':'NGUON-THU-A'}),(vd.bill_doi_tac,{}),
           (vd.suc_khoe,{}),(vd.hop_thu,{}),(vd.ds_thu,{}),(vd.tai_thu_goc,{}),
           (vd.tai_thu_nguon,{'name':'NGUON-THU-A'}),(vd.tai_tep_nguon,{'name':'NGUON-THU-A'}),
           (vd.xem_truoc,{}),(vd.ung_vien_tien_ve,{})]
    with _world(scope=['DSVN'],roles=['Accounts User']), patch.object(vd,'_cong_ty_xem',side_effect=AssertionError('phạm vi trước cửa')), patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')), patch.object(frappe,'get_doc',side_effect=AssertionError('hồ sơ trước cửa')):
        for fn,args in reads:
            assert bi_chan(fn,**args)[1]=='Bạn chưa được vào mục này.'
    with _world(['DSVN'],scope=['DSVN']),du_lieu_dsvn():
        kq=vd.ds();assert [r.name for r in kq['hang']]==['NGUON-THU-A'] and kq['tong']['tat_ca']==100
        ct=vd.chi_tiet('NGUON-THU-A');assert ct['dong'] and not ct['nguon']['tai_khoan']
        assert ct['quyen']==dict(duyet=0,cua_minh=0,xac_nhan=0) and ct['doc_lai_tep']==0
        assert '/tai_' not in ct['nguon']['tep'] and 'tai_tep_nguon?' in ct['nguon']['tep']
        bi_chan(vd.chi_tiet,'NGUON-THU-B')
        for fn,args in [(vd.nhan,{}),(vd.doi_chieu_lai,{'name':'NGUON-THU-A'}),(vd.chon_tien_ve,{}),(vd.bo_chon_tien_ve,{}),(vd.doc_lai_tep,{}),(vd.doc_hop_thu_ngay,{})]:
            bi_chan(fn,**args)


@ca('B2b DSVN: nền có nguồn và dòng, giữ kết quả, lỗi và truy vấn ngoài ảnh chụp')
def dsvn_nen():
    for scope in ([],CU_12):
        for fn,args in [('ds',{}),('chi_tiet',{'name':'NGUON-THU-A'})]:
            out=[]
            for mod in [nen_cu(vd,fn),vd]:
                with _world(scope=scope,roles=['Accounts User']),du_lieu_dsvn(mod) as calls:
                    kq=getattr(mod,fn)(**args);out.append((kq,calls))
            assert out[0]==out[1],fn
            with _world(scope=scope):
                assert bi_chan(getattr(nen_cu(vd,fn),fn),**args)==bi_chan(getattr(vd,fn),**args)


@ca('B2b DSVN: phản hồi sau ghi và khối đơn bán không bị cửa ô thu chặn')
def dsvn_dung_chung():
    with _world(scope=['DSVN'],roles=['Accounts User']),du_lieu_dsvn():
        assert vd._doc_chi_tiet('NGUON-THU-A')['dong']
        assert vd.cua_hoa_don('HD-THU')
    import ast
    tree=ast.parse(Path(vd.__file__).read_text())
    for name in ['doi_chieu_lai','chon_tien_ve','bo_chon_tien_ve']:
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        assert any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_doc_chi_tiet' for n in ast.walk(fn))


@ca('B2b DSVN: tải kiểm công ty và quan hệ nguồn, thư trước tên tệp và bytes')
def dsvn_tep():
    from vagabond import doi_soat_thu
    with _world(['DSVN'],scope=['DSVN']),du_lieu_dsvn(), patch.object(doi_soat_thu,'thu_goc',return_value={'ten':'thu.eml','noi_dung':'VEhV'}) as thu:
        assert vd.tai_thu_nguon('NGUON-THU-A')['ten']=='thu.eml'
        bi_chan(vd.tai_thu_nguon,'NGUON-THU-B');assert thu.call_count==1
        with patch.object(frappe.db,'get_value',side_effect=['CT-THU-A',Dong(company='CT-THU-A',thu='THU-B'),'CT-THU-B']):
            bi_chan(vd.tai_thu_nguon,'NGUON-THU-A')
        assert thu.call_count==1
        def file(dt,loc):
            assert loc=='F-THU'
            return Dong(file_name='thu.pdf',get_content=lambda:b'THU')
        with patch.object(frappe,'get_doc',side_effect=file),patch.object(frappe.local,'response',{},create=True):
            vd.tai_tep_nguon('NGUON-THU-A');assert frappe.local.response['filecontent']==b'THU'
            bi_chan(vd.tai_tep_nguon,'NGUON-THU-B')


@contextmanager
def du_lieu_ht(mod=None):
    from vagabond import hoan_tien as ht
    mod = mod or ht
    calls=[]
    rows=[Dong(name='HT-THU-'+x, hoa_don='HD-THU-'+x, hoa_don_tra='',phieu_chi='PC-THU-'+x,phieu_thu='',
               khach='KH-THU',so_tien=t,loai_hoan='Tra hang',trang_thai='Cho chi',da_doi_soat=0,
               noi_dung_ck='',so_hddt='',diem_ban='',so_tk='TK-KHACH-THU',ten_tk='Tên thử',ngan_hang='Ngân hàng thử',
               creation='2026-12-01', ma_don_pancake='',ly_do='Thử',dien_giai='Thử',nguoi_duyet='',ma_gd='GD-THU',
               ngay_doi_soat='',ly_do_tu_choi='',nguoi_tu_choi='',sdt='',loi_sinh_ct='') for x,t in [('A',100),('B',200)]]
    def read(dt, **kw):
        calls.append(('read',dt,copy.deepcopy(kw)))
        rs=rows if dt==ht.DT else ([Dong(name='HD-THU-'+x,company='CT-THU-'+x,custom_hddt_so='SO-THU',vgb_quay='QUAY-THU',customer_name='Khách thử') for x in ['A','B']] if dt==ht.SI else [])
        return [copy.deepcopy(r) for r in rs if khop(r,kw.get('filters'))]
    def value(dt,name,field,**kw):
        calls.append(('value',dt,name,field))
        if dt==ht.DT:
            r=next((r for r in rows if r.name==name),None)
            return r.get(field) if r else None
        if dt==ht.SI:
            if isinstance(field,list):return Dong(custom_hddt_so='SO-THU')
            return 'CT-THU-A' if field=='company' else 'SO-THU'
        return None
    def doc(dt,name):
        calls.append(('doc',dt,name))
        if dt==ht.DT:return copy.deepcopy(next(r for r in rows if r.name==name))
        if dt==ht.SI:
            class Doc(types.SimpleNamespace):
                def get(self,k,default=None):return getattr(self,k,default)
            return Doc(name=name,company='CT-THU-A',posting_date='2026-12-01',grand_total=100,outstanding_amount=0,items=[])
        raise AssertionError((dt,name))
    from vagabond import bo_sao_ke_luong, don_huy
    with ExitStack() as st:
        for obj,name,kw in [(frappe,'get_all',dict(side_effect=read)),(frappe,'get_doc',dict(side_effect=doc)),
            (frappe.db,'get_value',dict(side_effect=value)),(frappe.db,'exists',dict(return_value=True)),
            (frappe.db,'set_value',dict(side_effect=lambda *a,**k:calls.append(('write',a,k)))),
            (frappe.db,'commit',dict(side_effect=lambda:calls.append(('commit',)))),
            (ncc,'_cong_ty_doc',dict(return_value='CT-THU-A')),
            (bo_sao_ke_luong,'duoc_bo',dict(return_value=False)),
            (don_huy,'_ten_diem',dict(return_value={'DIEM-THU':'Điểm thử'})),
            (don_huy,'diem_cua_phieu',dict(return_value='DIEM-THU'))]:
            st.enter_context(patch.object(obj,name,**kw))
        st.enter_context(patch.object(frappe.db,'has_column',return_value=False,create=True))
        st.enter_context(patch.object(ht,'_ma_doc_cong_ty',side_effect=lambda ct,ho_so=None:['HT-THU-A']))
        overrides={'_ten_diem':lambda:{'DIEM-THU':'Điểm thử'},'diem_cua_phieu':lambda *a:'DIEM-THU','_cd':lambda:dict(kho_huy='Kho thử',tk_chi='TK-THU'),
                   '_tien_da_nhan':lambda *a,**k:100, '_onepay_da_ve':lambda *a,**k:(0,[]),
                   '_tien_da_nhan_tien_du':lambda *a,**k:100,'_hddt_cua_don':lambda *a,**k:None}
        st.enter_context(patch.dict(ht.__dict__,overrides))
        if mod is not ht:st.enter_context(patch.dict(mod.__dict__,overrides))
        # v1239: hai nguồn tiền mới (thẻ, tiền mặt) có ca riêng thu_soat_hoan_tien_1239; ở đây đứng yên để so nền cũ.
        from vagabond import soat_hoan_tien
        for ten in ('tien_the','tien_mat'):st.enter_context(patch.object(soat_hoan_tien,ten,lambda *a,**k:0))
        yield calls


@ca('B2b HT: thu cửa trước dữ liệu; thêm đọc đúng phiếu, che tài khoản và không ghi bù')
@cua_ban_that()
def ht_cua():
    from vagabond import hoan_tien as ht, don_huy
    reads=[(ht.ds,()),(ht.xuat_excel,()),(ht.chi_tiet_ht,('HT-THU-A',)),
           (ht.tai_tep_ht,('HT-THU-A','F-THU')),(ht.anh_ht,('HT-THU-A','F-THU')),(don_huy.ds_phieu_ht,())]
    with _world(scope=['HT'],roles=['Accounts User']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
        for fn,args in reads:assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['HT'],scope=['HT']),du_lieu_ht() as calls:
        ds=ht.ds();assert [r.name for r in ds['ds']]==['HT-THU-A']
        assert ds['ds'][0]['so_hddt']=='SO-THU' and ds['ds'][0]['so_tk']=='' and ds['tk_chi']==''
        ct=ht.chi_tiet_ht('HT-THU-A');assert ct['so_hddt']=='SO-THU' and ct['don'] and ct['chi_doc']==1
        assert not ct['so_tk'] and not ct['noi_dung_ck'] and ct['duoc_tu_choi']==0
        dh=don_huy.ds_phieu_ht();assert [r.name for r in dh['dong']]==['HT-THU-A'] and dh['dong'][0]['diem_ban']=='DIEM-THU'
        assert not dh['dong'][0]['so_tk']
        assert not [r for r in calls if r[0] in ('write','commit')],calls
        bi_chan(ht.chi_tiet_ht,'HT-THU-B')
        for fn,args in [(ht.tu_choi,('HT-THU-A','Thử từ chối')),(ht.dinh_unc,()),(ht.hoan_thanh,()),(ht.gan_gd_vao,()),(ht.khop_tay,('HT-THU-A','GD-THU')),(ht.sinh_lai,())]:
            bi_chan(fn,*args)


@ca('B2b HT: nền có dữ liệu giữ lỗi, truy vấn và ghi bù cũ ở cả hai danh sách')
@cua_ban_that()
def ht_nen():
    from vagabond import hoan_tien as ht, don_huy
    for scope in ([],CU_12):
        for mod,fn,args in [(ht,'ds',{}),(ht,'chi_tiet',{'ho_so':'HT-THU-A'}),(don_huy,'ds_phieu',{})]:
            out=[]
            for obj in [nen_cu(mod,fn),mod]:
                with _world(scope=scope,roles=['Accounts User']),du_lieu_ht(obj) as calls:
                    kq=getattr(obj,fn)(**args)
                    # v1239: hai ô mới của khối đơn gốc, chỉ thêm, mọi ô cũ giữ nguyên.
                    for o in ('da_nhan_the','da_nhan_tien_mat'):(kq.get('don') or {}).pop(o,None)
                    # v1303: phiếu nói mình đang ở lô chi nào, chỉ thêm.
                    if fn=='chi_tiet':kq.pop('lo_chi',None)
                    out.append((kq,calls))
            assert out[0]==out[1],(fn,out)
            assert any(c[0]=='write' for c in out[0][1]),fn
            with _world(scope=scope):assert bi_chan(getattr(nen_cu(mod,fn),fn),**args)==bi_chan(getattr(mod,fn),**args)


@ca('B2b HT: SQL chỉ lấy hồ sơ có chứng từ neo và mọi liên kết cùng công ty')
def ht_sql():
    import sqlite3
    from vagabond import hoan_tien as ht
    db=sqlite3.connect(':memory:')
    db.execute('create table `tabVagabond Hoan Tien` (name text, hoa_don text, hoa_don_tra text, phieu_chi text, phieu_thu text)')
    for dt in ['Sales Invoice','Payment Entry']:
        db.execute('create table `tab%s` (name text, company text)' % dt)
        db.executemany('insert into `tab%s` values (?,?)' % dt,[('A','CT-THU-A'),('B','CT-THU-B')])
    db.executemany('insert into `tabVagabond Hoan Tien` values (?,?,?,?,?)',[
        ('DUNG','A','','A','A'),('PANCAKE','','','A','A'),('KHAC','B','','B',''),
        ('TRON','A','','B',''),('TRA-KHAC','A','B','',''),('THIEU','','','',''),('MAT','MAT','','A','')])
    def sql(q,args):return [r[0] for r in db.execute(q.replace('%(ct)s',':ct').replace('%(name)s',':name'),args)]
    with patch.object(frappe.db,'sql_list',create=True,side_effect=sql):
        assert ht._ma_doc_cong_ty('CT-THU-A')==['DUNG','PANCAKE']
        assert ht._ma_doc_cong_ty('CT-THU-A','TRON')==[]
    db.close()


@ca('B2b HT: tệp qua phiếu; thu ô không chặn cửa PHHUY và đơn bán; None giữ vai cũ')
@cua_ban_that()
def ht_tep_chung():
    from vagabond import hoan_tien as ht, don_huy, quyen_vao
    with _world(['HT'],scope=['HT']),du_lieu_ht(),patch.object(ht,'ruot_tep_b64',return_value={'b64':'VEhV'}) as body:
        def value(dt,loc,fields,**kw):
            if dt==ht.DT:return 'PC-THU-A'
            assert dt=='File'
            if loc==dict(name='F-THU',attached_to_doctype=ht.PE,attached_to_name='PC-THU-A'):
                return Dong(name='F-THU',file_name='thu.pdf',file_url='/private/files/thu.pdf')
            return None
        with patch.object(frappe.db,'get_value',side_effect=value):
            assert ht.tai_tep_ht('HT-THU-A','F-THU')['b64']=='VEhV'
            bi_chan(ht.tai_tep_ht,'HT-THU-A','F-KHAC');bi_chan(ht.tai_tep_ht,'HT-THU-B','F-THU')
            assert body.call_count==1
    with _world(scope=['HT'],roles=['Accounts User']),du_lieu_ht():
        assert ht.chi_tiet('HT-THU-A')['name']=='HT-THU-A'
        assert len(don_huy.ds_phieu()['dong'])==2
    with _world(scope=['HT']), patch.object(quyen_vao,'duoc_vao',return_value=False):
        assert bi_chan(ht.chi_tiet,'HT-THU-A')[1]=='Bạn chưa được vào mục này.'
        assert bi_chan(don_huy.tai_tep)[1]=='Bạn chưa được vào mục này.'
    with _world(scope=['HT']),patch.object(quyen_vao,'duoc_vao',return_value=None):
        assert 'bán hàng' in bi_chan(ht.chi_tiet,'HT-THU-A')[1]


@contextmanager
def du_lieu_bt(mod=None):
    from vagabond import but_toan as bt, but_toan_sao_ke as bsk
    mod=mod or bt
    rows=[Dong(name='JE-THU-'+x, company='CT-THU-'+x,posting_date='2026-12-01',docstatus=1,
               total_debit=t,user_remark='Chuyển TK-GIA-THU',title='Thử',cheque_no='TK-GIA-THU',
               accounts=[Dong(name='DONG-THU',account='112-THU',debit_in_account_currency=t,
                              credit_in_account_currency=0,user_remark='TK-GIA-THU')]) for x,t in [('A',100),('B',200)]]
    calls=[]
    def read(dt,**kw):
        calls.append(('read',dt,copy.deepcopy(kw)))
        return [copy.deepcopy(r) for r in rows if khop(r,kw.get('filters'))] if dt=='Journal Entry' else []
    def value(dt,name,fields,**kw):
        calls.append(('value',dt,name,fields))
        if dt=='Journal Entry':return 'CT-THU-A' if name=='JE-THU-A' else 'CT-THU-B'
        return Dong(account_name='Tiền ngân hàng',account_number='112')
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=value))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=lambda dt,name:copy.deepcopy(next(r for r in rows if r.name==name))))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.object(bt,'_cty',return_value='CT-THU-A'))
        st.enter_context(patch.object(bsk,'tom_tat_ds',return_value={}))
        st.enter_context(patch.object(bsk,'_giu_bo',return_value=False))
        st.enter_context(patch.object(bsk,'_goi_y',return_value=None))
        st.enter_context(patch.object(bsk,'_tk_ngan_hang',return_value={'112-THU':{'bank_account':['BA-THU'],'nhan':'Ngân hàng thử','dong_bo':1}}))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=lambda q,a,**k:calls.append(('sql',q,a)) or []))
        st.enter_context(patch.dict(mod.__dict__,{'_cty':lambda:'CT-THU-A','_tk_ngan_hang_cty':lambda c:[{'tk':'112-THU','mo_ta':'TK-GIA-THU'}]}))
        yield calls


@ca('B2b BT: thu cửa trước dữ liệu, thêm đọc công ty và định khoản nhưng không lập, gắn, ghi sổ')
def bt_cua():
    from vagabond import but_toan as bt, but_toan_sao_ke as bsk
    with _world(scope=['BT'],roles=['Accounts User']),patch.object(bt,'_cty',side_effect=AssertionError('đọc công ty trước cửa')):
        for fn,args in [(bt.danh_sach,()),(bt.xem_bt,('JE-THU-A',)),(bt.danh_sach_mau_bt,())]:
            assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['BT'],scope=['BT']),du_lieu_bt() as calls:
        ds=bt.danh_sach();assert [r.name for r in ds['rows']]==['JE-THU-A'] and ds['tong']==100
        assert ds['lap_duoc']==0 and ds['ghi_duoc']==0 and not ds['rows'][0]['cheque_no']
        ct=bt.xem_bt('JE-THU-A');assert ct['dong'] and ct['ghi_duoc']==0 and ct['sua_duoc']==0
        assert 'TK-GIA-THU' not in json.dumps(ct,ensure_ascii=False)
        assert ct['sao_ke']['phia'][0]['bank_account']==[] and ct['sao_ke']['phia'][0]['gan_duoc']==0
        assert any(c[0]=='sql' and 'a.company=%(ct)s' in c[1] and c[2].get('ct')=='CT-THU-A' for c in calls)
        assert bt.danh_sach_mau_bt()['tk_ngan_hang']==[]
        bi_chan(bt.xem_bt,'JE-THU-B')
        for fn,args in [(bt.tao,([],)),(bt.ghi_so,('JE-THU-A',)),(bt.huy,('JE-THU-A',)),(bt.doi_tai_khoan,('JE-THU-A','DONG-THU','112-THU')),(bsk.gan,('JE-THU-A','112-THU',[])),(bsk.bo_gan,('JE-THU-A','GD-THU'))]:bi_chan(fn,*args)


@ca('B2b BT: nền có bút toán giữ kết quả/lỗi/truy vấn, bộ chọn SKCHO còn dùng khi BT bị thu')
def bt_nen_chung():
    from vagabond import but_toan as bt, but_toan_sao_ke as bsk,quyen_vao
    for scope in ([],CU_12):
        for fn,args in [('danh_sach',{}),('xem',{'ma':'JE-THU-A'}),('danh_sach_mau',{})]:
            out=[]
            for mod in [nen_cu(bt,fn),bt]:
                with _world(scope=scope,roles=['Accounts User']),du_lieu_bt(mod) as calls:
                    out.append((getattr(mod,fn)(**args),calls))
            assert out[0]==out[1],fn
            with _world(scope=scope):assert bi_chan(getattr(nen_cu(bt,fn),fn),**args)==bi_chan(getattr(bt,fn),**args)
    with _world(scope=['BT'],roles=['Accounts User']),du_lieu_bt():
        assert bt.xem('JE-THU-A')['dong'] and bt.danh_sach_mau()['mau']
        assert bt.tim_tai_khoan()=={'rows':[]}
        with patch.object(bsk,'_doc_je',side_effect=ValueError('tới bộ chọn')):
            try:bsk.ung_vien('JE-THU-A','112-THU')
            except ValueError as e:assert str(e)=='tới bộ chọn'
            else:raise AssertionError('không chạy bộ chọn')
    with _world(roles=['Accounts User']),patch.object(quyen_vao,'duoc_vao',return_value=False):
        for fn,args in [(bt.xem,('JE-THU-A',)),(bt.danh_sach_mau,()),(bsk.ung_vien,('JE-THU-A','112-THU'))]:assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(),patch.object(quyen_vao,'duoc_vao',return_value=None):
        assert 'xem bút toán' in bi_chan(bt.xem,'JE-THU-A')[1]


@contextmanager
def du_lieu_skcho(mod=None):
    from vagabond import sao_ke_cho as sk, tin_tai_chinh, doi_soat_sepay as dss, doi_soat_ck
    # cua_ban_that đã nạp cổng vai từ nguồn, không import mô đun mạng.
    ban_hang=__import__('sys').modules['vagabond.ban_hang']
    mod=mod or sk
    banks=[Dong(name='BA-THU-'+x,company='CT-THU-'+x,is_company_account=1,bank='Ngân hàng thử',account='112-THU-'+x,bank_account_no='TK-GIA-THU',disabled=0) for x in ['A','B']]
    rows=[Dong(name='GD-THU-'+x,bank_account='BA-THU-'+x,description='Chuyển TK-GIA-THU',reference_number='',date='2026-12-01',deposit=t,withdrawal=0,unallocated_amount=t,docstatus=1) for x,t in [('A',100),('B',200)]]
    calls=[]
    def read(dt,**kw):
        calls.append(('read',dt,copy.deepcopy(kw)))
        rr=banks if dt=='Bank Account' else []
        return [Dong({k:r.get(k) for k in kw['fields']}) for r in rr if khop(r,kw.get('filters'))]
    def sql(q,a=None,**kw):
        calls.append(('sql',q,a))
        if 'tabBank Transaction' in q and 'withdrawal > 0' not in q:
            return [copy.deepcopy(r) for r in rows if r.bank_account in a[-1]]
        return []
    import ast, re, sys
    src=Path(sk.__file__).with_name('tin_ban_hang.py').read_text()
    tin=types.ModuleType('vagabond.tin_ban_hang');tin.__dict__.update(re=re,flt=frappe.utils.flt)
    tree=ast.parse(src)
    for n in tree.body:
        if (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='RE_DON_PANCAKE' for t in n.targets)) or (isinstance(n,ast.FunctionDef) and n.name in ('don_pancake_trong','loc_tien_chua_gan')):
            exec(ast.get_source_segment(src,n),tin.__dict__)
    with ExitStack() as st:
        st.enter_context(patch.dict(sys.modules,{'vagabond.tin_ban_hang':tin}))
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=lambda dt,n,f,**kw:'112-THU-A' if dt=='Bank Account' else None))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=lambda dt,n:copy.deepcopy(next(r for r in rows if r.name==n))))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
        st.enter_context(patch.object(frappe.db,'sql_list',create=True,side_effect=lambda q,a:calls.append(('sql_list',q,a)) or []))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-THU-A'))
        st.enter_context(patch.object(tin_tai_chinh,'_tk_cong_ty',return_value={'BA-THU-A','BA-THU-B'}))
        st.enter_context(patch.object(dss,'nhan_tai_khoan',side_effect=lambda *a: ({},[],{})))
        st.enter_context(patch.object(doi_soat_ck,'bang_dau_he',return_value=[]))
        st.enter_context(patch.object(ban_hang,'_gd_co_chu_toan_he',return_value={},create=True))
        st.enter_context(patch.dict(mod.__dict__,{'tk_cho_doi_tac':lambda ct:{},'no_the_cong_ty':lambda *a,**k:{}}))
        yield calls


@ca('B2b SKCHO: thu trước dữ liệu, tổng đúng công ty, che tài khoản, không gắn/gỡ/ghi sổ')
@cua_ban_that()
def skcho_cua():
    from vagabond import sao_ke_cho as sk, but_toan_sao_ke as bsk, sao_ke_duyet as sd, but_toan as bt
    with _world(scope=['SKCHO'],roles=['Accounts User']),patch.object(sk,'tk_cong_ty',side_effect=AssertionError('đọc trước cửa')):
        for fn,args in [(sk.danh_sach,()),(sk.but_toan_cho,('GD-THU-A',))]:
            assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['SKCHO'],scope=['SKCHO']),du_lieu_skcho() as calls:
        r=sk.danh_sach();assert [d['name'] for d in r['rows']]==['GD-THU-A'] and r['tong']['vao']==100
        assert r['lap_duoc']==0 and r['duyet_duoc']==0 and 'TK-GIA-THU' not in json.dumps(r,ensure_ascii=False)
        assert sk.danh_sach(tu_khoa='TK-GIA-THU')['rows']==[]
        assert sk.but_toan_cho('GD-THU-A')['con']==100
        assert any(c[0]=='sql_list' and 'j.company=%s' in c[1] and c[2][-1]=='CT-THU-A' for c in calls)
        for c in calls:
            if c[0]=='sql' and 'tabBank Transaction' in c[1]: assert set(c[2][-1])=={'BA-THU-A'}
        bi_chan(sk.but_toan_cho,'GD-THU-B');bi_chan(sk.but_toan_cho,'GD-KHONG-CON-CHO')
        for fn,args in [(bt.tao,([],)),(bt.ghi_so,('JE-THU-A',)),(bsk.gan,('JE-THU-A','112-THU-A',[])),(bsk.bo_gan,('JE-THU-A','GD-THU-A')),(sd.duyet_doi_tac,('GD-THU-A',)),(sd.duyet_loat,([] ,))]:bi_chan(fn,*args)


@ca('B2b SKCHO: nền có sao kê giữ kết quả/truy vấn/lỗi, lịch và bộ chọn ô khác không bị thu')
@cua_ban_that()
def skcho_nen_chung():
    from vagabond import sao_ke_cho as sk, but_toan as bt, but_toan_sao_ke as bsk, doi_soat_sepay as dss
    for scope in ([],CU_12):
        for fn,args in [('danh_sach',{}),('but_toan_cho',{'giao_dich':'GD-THU-A'})]:
            out=[]
            for mod in [nen_cu(sk,fn),sk]:
                with _world(scope=scope,roles=['Accounts User']),du_lieu_skcho(mod) as calls:
                    out.append((getattr(mod,fn)(**args),calls))
            assert out[0]==out[1],(fn,out)
            with _world(scope=scope):assert bi_chan(getattr(nen_cu(sk,fn),fn),**args)==bi_chan(getattr(sk,fn),**args)
    with _world(scope=['SKCHO'],roles=['Accounts User']),du_lieu_skcho(),patch.object(bt,'_cty',return_value='CT-THU-A'):
        assert len(sk.tien_vao())==2 and sk.tien_ra()==[]
        assert bt.danh_sach_mau()['mau'] and bt.tim_tai_khoan()=={'rows':[]}
        with patch.object(bsk,'_doc_je',side_effect=ValueError('tới bộ chọn')):
            try:bsk.ung_vien('JE-THU','112-THU')
            except ValueError as e:assert str(e)=='tới bộ chọn'
            else:raise AssertionError('ô BT bị chặn theo SKCHO')
        # Bộ khớp SePay của màn khác giữ nguyên, không bị đưa qua cửa SKCHO.
        import ast
        source=Path(dss.__file__).read_text();fn=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='ung_vien')
        assert 'kiem_doc_o' not in ast.get_source_segment(source,fn)


@ca('B2b bốn ô: cửa thật chỉ đọc một dấu trong request ngoài ảnh chụp')
@cua_ban_that()
def bon_o_dau():
    from vagabond import quyen_hieu_luc as h, sao_ke_cho as sk, hoan_tien as ht, but_toan as bt
    for state in [dict(da_tung_bat=False,the_he=0,ban='',pham_vi=[]),dict(da_tung_bat=True,the_he=1,ban='BAN-12-THU',pham_vi=sorted(CU_12))]:
        calls=[]
        with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), \
                patch.object(frappe.db,'sql',side_effect=lambda *a,**kw:calls.append(a) or [(json.dumps(state),)]), \
                patch.object(frappe,'get_roles',return_value=['Accounts User']), \
                patch.object(h,'doc_ban',side_effect=AssertionError('đọc ảnh chụp ngoài phạm vi')), ExitStack() as st:
            for mod,core in [(vd,'_doc_ds'),(ht,'_doc_ds'),(bt,'_doc_danh_sach'),(sk,'_doc_danh_sach')]:st.enter_context(patch.object(mod,core,return_value={'dong':['THU']}))
            for fn in [vd.ds,ht.ds,bt.danh_sach,sk.danh_sach]*2:
                assert fn()=={'dong':['THU']} and len(calls)==1


@ca('B2b bốn ô: app thật truyền cửa riêng, thu ô, nút ghi và màn khác')
def bon_o_hanh_vi():
    import subprocess
    subprocess.run(['node',str(Path(__file__).parent/'hanh_vi/quyen_bon_o.cjs')],check=True)


@ca('B2b DSVN: SQL tổng và đường Trùng không lấy dòng khác công ty dù chung nguồn/khoá')
def dsvn_sql():
    import sqlite3
    db=sqlite3.connect(':memory:')
    for dt in [vd.DT_DONG,vd.DT_TRUNG]:db.execute('create table `tab%s` (nguon text, khoa text, company text, thuc_nhan real)' % dt)
    db.executemany('insert into `tab%s` values (?,?,?,?)' % vd.DT_DONG,[('N','K1','A',100),('N','K2','B',900)])
    db.executemany('insert into `tab%s` values (?,?,?,?)' % vd.DT_TRUNG,[('N','K1','A',100),('N','K2','A',50),('N','K3','B',800)])
    def sql(q,a):return db.execute(q.replace('%(n)s','(:n)').replace('%(ct)s',':ct'),dict(n=a['n'][0],ct=a.get('ct'))).fetchall()
    with patch.object(frappe.db,'sql',side_effect=sql):
        assert vd._tong_duy_nhat(['N'])==1800
        assert vd._tong_duy_nhat(['N'],'A')==150
    db.close()
    calls=[]
    def read(dt,**kw):
        calls.append((dt,kw));assert kw['filters']['company']=='A'
        return [Dong(khoa='K-THU',nguon='N-THU',diem_ban='DIEM-A')]
    with patch.object(frappe,'get_all',side_effect=read):
        assert vd._diem_qua_trung(['N-THU'],'A')=={'N-THU':{'DIEM-A'}}
    assert len(calls)==2


@ca('B2b DSVN: tệp thư gốc, Communication và tải tay cũ chỉ theo quan hệ của nguồn')
def dsvn_tep_cu():
    from vagabond.doi_soat_thu import DT_THU
    for kenh, lien in [('Hộp thư đối soát',{'attached_to_doctype':DT_THU,'attached_to_name':'THU-A'}),
                      ('Email',{'attached_to_doctype':'Communication','attached_to_name':'COMM-A'}),
                      ('Tải tay',{'owner':'thu@example.invalid','attached_to_doctype':['is','not set'],'attached_to_name':['is','not set']})]:
        n=Dong(company='CT-THU-A',tep='/private/files/thu.pdf',thu='THU-A' if kenh=='Hộp thư đối soát' else '',
               communication='COMM-A' if kenh=='Email' else '',kenh_nhan=kenh,owner='thu@example.invalid')
        def value(dt,name,fields,**kw):
            if dt==vd.DT_NGUON:return n.company if fields=='company' else n
            if dt==DT_THU:return n.company
            if dt=='File':return 'F-THU' if name==dict(file_url=n.tep,**lien) else None
            raise AssertionError(dt)
        with _world(['DSVN'],scope=['DSVN']),patch.object(ncc,'_cong_ty_doc',return_value=n.company), \
                patch.object(frappe.db,'get_value',side_effect=value),patch.object(vd,'_cong_ty_cua_thu',return_value=n.company), \
                patch.object(frappe,'get_doc',return_value=Dong(file_name='thu.pdf',get_content=lambda:b'THU')) as content, \
                patch.object(frappe.local,'response',{},create=True):
            vd.tai_tep_nguon('NGUON-THU');assert frappe.local.response['filecontent']==b'THU'
            content.assert_called_once_with('File','F-THU')
            # Sai chủ tệp, sai thư hoặc sai quan hệ: không đọc metadata/bytes.
            with patch.object(frappe.db,'get_value',side_effect=lambda dt,*a,**k:None if dt=='File' else value(dt,*a,**k)):
                bi_chan(vd.tai_tep_nguon,'NGUON-THU')
            assert content.call_count==1


@ca('v1239 HT: người chỉ xem không thấy, không tải được ảnh khung chat trên phiếu và trên phiếu chi; vai bán hàng vẫn tải')
@cua_ban_that()
def ht_anh_chat():
    from vagabond import hoan_tien as ht, don_huy
    tep=[Dong(name='F-CHAT',file_name='khung-chat-HT-THU-A-abc.png',file_url='/private/files/a.png',creation='2026-12-01',file_size=1),
         Dong(name='F-BANH',file_name='banh.png',file_url='/private/files/b.png',creation='2026-12-01',file_size=1)]
    chu={'HT-THU-A':ht.DT,'PC-THU-A':ht.PE}
    def boc():
        goc=frappe.get_all
        def read(dt,**kw):
            if dt!='File':return goc(dt,**kw)
            f=kw.get('filters') or {};ma=f.get('attached_to_name')
            if 'name' in f:
                rs=[t for t in tep if t.name in f['name'][1]]
            else:
                rs=[Dong(t,attached_to_name=m) for m in (ma[1] if isinstance(ma,list) else [ma]) if chu.get(m)==f.get('attached_to_doctype') for t in tep]
            return [r[kw['pluck']] for r in rs] if kw.get('pluck') else rs
        return patch.object(frappe,'get_all',side_effect=read)
    def value(dt,loc,fields,**kw):
        if dt==ht.DT:return 'PC-THU-A'
        return next((t for t in tep if dt=='File' and t.name==loc['name'] and chu.get(loc['attached_to_name'])==loc['attached_to_doctype']),None)
    def ma(ds):return sorted({x['tep'] for x in ds})
    with _world(['HT'],scope=['HT']),du_lieu_ht(),boc(),patch.object(ht,'ruot_tep_b64',return_value={'b64':'VEhV'}) as ruot:
        assert ma(ht.ds()['ds'][0]['anh'])==['F-BANH']
        ct=ht.chi_tiet_ht('HT-THU-A');assert (ma(ct['anh']),ma(ct['unc']))==(['F-BANH'],['F-BANH'])
        dh=don_huy.ds_phieu_ht()['dong'][0];assert ma(dh['unc']+dh['bang_chung'])==['F-BANH']
        with patch.object(frappe.db,'get_value',side_effect=value):
            for fn in (ht.tai_tep_ht,ht.anh_ht):bi_chan(fn,'HT-THU-A','F-CHAT')
            assert not ruot.call_count
            assert ht.tai_tep_ht('HT-THU-A','F-BANH')['b64']=='VEhV'
    with _world(scope=['HT'],roles=['Accounts User']),du_lieu_ht(),boc(),patch.object(ht,'ruot_tep_b64',return_value={'b64':'VEhV'}):
        assert ma(ht.chi_tiet('HT-THU-A')['anh'])==['F-BANH','F-CHAT']
        with patch.object(frappe.db,'get_value',side_effect=value),patch.object(ht,'_cong_ty_doc',return_value=None):
            assert ht._tep_ht('HT-THU-A','F-CHAT').name=='F-CHAT'
