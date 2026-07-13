import pdfplumber
import re
from datetime import datetime
from io import BytesIO

def extract_faktur_data(pdf_file):
    """
    Extract data dari PDF Faktur Pajak
    Returns: list of faktur dictionaries
    """
    faktur_dict = {}
    
    try:
        # Read PDF file
        if isinstance(pdf_file, str):
            pdf = pdfplumber.open(pdf_file)
        else:
            pdf_bytes = pdf_file.read()
            pdf = pdfplumber.open(BytesIO(pdf_bytes))
        
        # Process each page
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            
            # Extract nomor faktur dari "Kode dan Nomor Seri Faktur Pajak"
            nomor_match = re.search(r'Kode dan Nomor Seri Faktur Pajak[:\s]+([0-9.]+)', text)
            if nomor_match:
                nomor_faktur = nomor_match.group(1).strip()
            else:
                nomor_faktur = None
            
            # Extract tanggal dari format "KOTA TANGERANG, 04 Januari 2025"
            tanggal_match = re.search(r'\d{1,2}\s+\w+\s+\d{4}', text)
            if tanggal_match:
                tanggal_str = tanggal_match.group(0)
                try:
                    tanggal = datetime.strptime(tanggal_str, '%d %B %Y')
                    # Set locale to Indonesian for month names
                    months = {
                        'Januari': 1, 'Februari': 2, 'Maret': 3, 'April': 4,
                        'Mei': 5, 'Juni': 6, 'Juli': 7, 'Agustus': 8,
                        'September': 9, 'Oktober': 10, 'November': 11, 'Desember': 12
                    }
                    parts = tanggal_str.split()
                    if len(parts) == 3:
                        day = int(parts[0])
                        month = months.get(parts[1], 1)
                        year = int(parts[2])
                        tanggal = f"{day:02d}/{month:02d}/{year}"
                    else:
                        tanggal = None
                except:
                    tanggal = None
            else:
                tanggal = None
            
            # Extract table data menggunakan pdfplumber table detection
            tables = page.extract_tables()
            
            if tables:
                for table in tables:
                    # Find the main items table (dengan kolom No, Kode Barang, etc)
                    for row_idx, row in enumerate(table):
                        # Cek jika ini header row dengan kolom "No"
                        if row and 'No' in str(row[0]):
                            # Process items rows
                            for item_row_idx in range(row_idx + 1, len(table)):
                                item_row = table[item_row_idx]
                                if item_row and len(item_row) >= 3:
                                    try:
                                        no = item_row[0]
                                        nama_barang = item_row[2]
                                        
                                        # Extract harga satuan dan jumlah dari format "Rp 166.936,91 x 11,00 Lainnya"
                                        harga_text = str(item_row[3] if len(item_row) > 3 else '')
                                        
                                        # Parse harga satuan
                                        harga_match = re.search(r'Rp\s*([0-9.,]+)', harga_text)
                                        if harga_match:
                                            harga_str = harga_match.group(1).replace('.', '').replace(',', '.')
                                            harga_satuan = float(harga_str)
                                        else:
                                            harga_satuan = 0
                                        
                                        # Parse jumlah barang
                                        jumlah_match = re.search(r'x\s*([0-9.,]+)', harga_text)
                                        if jumlah_match:
                                            jumlah_str = jumlah_match.group(1).replace('.', '').replace(',', '.')
                                            jumlah = float(jumlah_str)
                                        else:
                                            jumlah = 0
                                        
                                        # Extract diskon
                                        diskon_text = str(item_row[4] if len(item_row) > 4 else '')
                                        diskon_match = re.search(r'Rp\s*([0-9.,]+)', diskon_text)
                                        if diskon_match:
                                            diskon_str = diskon_match.group(1).replace('.', '').replace(',', '.')
                                            diskon = float(diskon_str)
                                        else:
                                            diskon = 0
                                        
                                        # Calculate DPP
                                        dpp = (harga_satuan * jumlah) - diskon
                                        
                                        # Store item
                                        item_key = f"{nomor_faktur}_{no}"
                                        if item_key not in faktur_dict:
                                            faktur_dict[item_key] = {
                                                'nomor_faktur': nomor_faktur,
                                                'no_item': no,
                                                'nama_barang': nama_barang,
                                                'harga_satuan': harga_satuan,
                                                'jumlah': jumlah,
                                                'diskon': diskon,
                                                'dpp': dpp,
                                                'tanggal': tanggal,
                                                'page': page_num + 1
                                            }
                                    except Exception as e:
                                        continue
        
        pdf.close()
        
    except Exception as e:
        raise Exception(f"Error parsing PDF: {str(e)}")
    
    return list(faktur_dict.values())


def parse_indonesian_date(date_str):
    """
    Parse Indonesian date format to dd/mm/yyyy
    """
    months = {
        'Januari': 1, 'Februari': 2, 'Maret': 3, 'April': 4,
        'Mei': 5, 'Juni': 6, 'Juli': 7, 'Agustus': 8,
        'September': 9, 'Oktober': 10, 'November': 11, 'Desember': 12
    }
    
    try:
        parts = date_str.strip().split()
        if len(parts) >= 3:
            day = int(parts[0])
            month = months.get(parts[1], 1)
            year = int(parts[2])
            return f"{day:02d}/{month:02d}/{year}"
    except:
        pass
    
    return date_str
