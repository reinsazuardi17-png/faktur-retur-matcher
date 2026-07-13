# Faktur Retur Matcher

Aplikasi untuk matching Retur Pajak ke Faktur Pajak berdasarkan barang dan DPP.

## Fitur

- Upload multiple PDF Faktur Pajak
- Upload Excel Retur Pajak
- Automatic matching berdasarkan nama barang
- Validasi DPP (tidak boleh lebih besar dari Faktur)
- Generate Excel hasil dengan detail matching

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
streamlit run app.py
```

## Cara Kerja

1. Upload multiple PDF Faktur Pajak
2. Upload Excel Retur
3. System akan:
   - Extract data dari PDF Faktur (nomor, barang, DPP, dll)
   - Merge halaman yang sama menjadi 1 invoice
   - Extract data dari Excel Retur (kode billing, barang, DPP)
   - Match barang Retur ke Faktur terbanyak
   - Validasi DPP tidak melebihi Faktur
   - Generate Excel hasil

## Output

Excel hasil matching dengan kolom:
- Kode Billing
- Nama Barang Retur
- DPP Retur
- Nomor Faktur Pajak (Referensi)
- Nama Barang di Faktur
- DPP Faktur
- Harga Satuan Faktur
- Jumlah Barang Faktur
- Tanggal Faktur
- Status
- Catatan
