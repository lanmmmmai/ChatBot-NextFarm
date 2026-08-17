# Crawler tai lieu ky thuat canh tac

Phuc vu **Bai toan A — chong bia dat**. Xem [../docs/CRAWLER_GUIDE.md](../docs/CRAWLER_GUIDE.md)
de biet nguyen tac goc.

## Nguyen tac

1. Khong hard-code so lieu nong hoc trong script. Moi con so phai den tu HTML tai ve.
2. Luu bang chung goc: HTML tho, URL cuoi cung sau redirect, HTTP status, thoi diem tai,
   hash cua ca bytes goc lan van ban da tach.
3. That bai thi ghi that bai. Khong thay bang du lieu mac dinh.
4. Tach roi 2 buoc: `crawl.py` chi lay van ban, `extract.py` chi de xuat cau — nguoi duyet quyet dinh.

## Chay

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r crawler/requirements.txt
cd crawler
python crawl.py                       # tai tat ca nguon trong sources.yaml
python crawl.py --only <id> [<id>...] # chay lai rieng vai nguon (giu ket qua cu trong manifest)
python extract.py                     # loc cau chua so lieu -> data/candidates.json
```

## Ket qua lan chay thuc te (17/08/2026)

5/7 nguon tai duoc, 34 cau ung vien, **tat ca `verified: false`**.

| Nguon | Ket qua |
|---|---|
| `ninhbinh_dua_chuot_dong` | ok — 6.848 ky tu |
| `ninhbinh_dua_chuot_quytrinh` | ok — 5.640 ky tu |
| `hatinh_dua_chuot_vietgap` | ok — 12.732 ky tu |
| `laichau_dua_chuot_xuanhe` | ok — 2.662 ky tu |
| `gso_lua_dong_xuan_2024` | ok — 10.535 ky tu (sau khi sua ten mien) |
| `hanoi_ca_chua` | **failed — HTTP 404**, can URL thay the |
| `lamdong_ca_chua` | **failed — HTTP 404**, can URL thay the |

Ung vien theo chi so: `nang_suat` 24, `ph` 6, `do_am` 3, `nhiet_do` 1, `ec` **0**.

> **`ec: 0` la ket qua that, khong phai loi.** Khong tai lieu nao trong 5 nguon nay
> nhac den EC. Nghia la kho tri thuc hien tai **khong duoc phep** tra loi cau hoi
> ve EC — bot phai noi "khong co du lieu". Tuong tu, ca 5 nguon deu ve **dua chuot
> va lua**; khong con nguon **ca chua** nao tai duoc.

## Nhung cho ban nay khac voi code mau trong CRAWLER_GUIDE.md

Ba loi thuc te, phat hien khi chay that:

1. **`extract.py` gan nham metric `ph` cho gan nhu moi cau.**
   Code mau dung `"ph" in sentence.lower()`. Trong tieng Viet chuoi `ph` nam trong
   *phan, phun, phat, phap, phong…* → logic goc cho ra **57 cau `ph`, phan lon la rac**.
   Ban nay dung regex khop nguyen tu (`(?<!\w)pH(?!\w)`, phan biet hoa thuong) → con
   **6 cau, ca 6 deu that su noi ve pH**. Tuong tu voi `EC`.

2. **`to_text` xoa nham ca bai viet.**
   Code mau `decompose()` the `header`. Trang `nso.gov.vn` (theme Avada/WordPress)
   boc ca `<main>` va `<article>` **ben trong** mot the `<header>` → tai ve 106 KB HTML
   nhung chi con 119 ky tu van ban, ma van "chay thanh cong". Ban nay uu tien lay khoi
   noi dung ngu nghia (`article` / `main` / `.post-content`…), chi khi khong tim thay
   moi rot ve cach loc cu; manifest ghi truong `extractor` de biet van ban lay tu dau.

3. **Doan encoding lam vo dau tieng Viet.**
   Code mau dat `r.encoding = r.apparent_encoding`, bo qua charset khai bao trong
   HTTP header va the `<meta>`. Ban nay truyen thang `r.content` (bytes) cho
   BeautifulSoup de no tu doc charset, va ghi encoding thuc te vao manifest.

Bo sung them:

- **Kiem tra `robots.txt`** truoc khi tai (guide muc 8 ghi la chua lam), ton trong
  `Crawl-delay` neu co, ghi ket qua kiem tra vao manifest.
- **`--only`** de chay lai rieng nguon loi ma khong xoa ket qua cac nguon khac.
- **`--insecure`** cho nguon nha nuoc het han chung chi; manifest ghi `tls_verified: false`
  de nguoi doc biet bang chung nay yeu hon. **Chua dung den o lan chay nay.**
- Mot cau chua nhieu chi so thi sinh nhieu ung vien (code mau `break` sau metric dau tien).

## Sua trong `sources.yaml` (khong sua code, khong them so lieu)

- `gso_lua_dong_xuan_2024`: `gso.gov.vn` → `nso.gov.vn` (chung chi TLS chi cap cho ten mien moi).
  Sau khi sua thi tai duoc.
- `hanoi_ca_chua`: `sonnptnt.hanoi.gov.vn` → `sonnmt.hanoi.gov.vn` (So doi ten).
  Ten mien moi song nhung **bai viet van 404** — de nguyen trang thai `failed`.

Khong di tim bai khac de "cuu" hai nguon 404: thay bang mot tai lieu khac ma van giu
`id`/`crop`/`publisher` cu la lam sai metadata trich dan. Viec chon URL thay the la
**viec cua nguoi**, khong phai cua script.

## Buoc tiep theo

1. **Duyet `data/candidates.json`** — doc tung cau, doi `verified` thanh `true` cho cau dung,
   ghi `reviewer`. Chi dong `verified: true` moi duoc nap vao vector DB.
2. Tim URL thay the cho 2 nguon 404, va bo sung nguon cho cay trong khac.
3. Tu so lieu da duyet, xay tap kiem thu cho Bai toan A.
4. Roi moi toi chunking, embedding, vector DB.

## Chua lam

- Chua xu ly nguon dang PDF (can `pypdf`).
- Chua xu ly trang render bang JavaScript.
- Chua chunk van ban, chua sinh embedding.
- Tach cau con bi vo do xuong dong trong HTML (vi du `nhiet_do` chi con "nhiet do 10").
  Nguoi duyet dung `sentence_index` de doi chieu voi file trong `data/text/`.
- Chua ra soat ban quyen / dieu khoan su dung cua tung trang.
