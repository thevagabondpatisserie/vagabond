// v952: chip lọc nằm trong ô sổ của hàng chip gọn (locGon ở 15-khuon-danh-sach.js). Bấm đúng đường người dùng:
// bấm chip của bộ lọc cho sổ ra rồi chọn; bộ lọc trên 8 lựa chọn thì chọn trong hộp có ô tìm.
async function bamChip(p, chon) {
  const chip = p.locator(chon);
  await chip.waitFor({state: 'attached'});
  const o = p.locator('[data-lcgo]').filter({has: p.locator(chon)});
  if (!await o.count()) return chip.click();
  if (!await o.isVisible()) {
    const viTri = await chip.evaluate(e => Array.from(e.closest('[data-lcgo]').querySelectorAll('.posc,.chip,[aria-pressed]')).indexOf(e));
    const so = await o.getAttribute('data-lcgo');
    await p.locator('[data-lcg]').filter({has: p.locator(chon)}).locator('[data-lcgn="' + so + '"]').click();
    if (!await o.isVisible()) return p.locator('.sh .shi[data-i="' + viTri + '"]').click();
  }
  return chip.click();
}
module.exports = {bamChip};
