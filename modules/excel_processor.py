import pandas as pd
from io import BytesIO

def extract_retur_data(excel_file):
    """
    Extract data dari Excel Retur Pajak
    Columns: BillDoc (Kode Billing), Material nm (Nama Barang), NET VALUE (DPP)
    Returns: list of retur dictionaries
    """
    try:
        # Read Excel file
        if isinstance(excel_file, str):
            df = pd.read_excel(excel_file)
        else:
            df = pd.read_excel(BytesIO(excel_file.read()))
        
        # Normalize column names (remove extra spaces)
        df.columns = df.columns.str.strip()
        
        retur_list = []
        
        for idx, row in df.iterrows():
            try:
                # Extract data sesuai requirement
                kode_billing = str(row.get('BillDoc', '')).strip()
                nama_barang = str(row.get('Material nm', '')).strip()
                dpp = float(row.get('NET VALUE', 0))
                
                if kode_billing and nama_barang:
                    retur_list.append({
                        'kode_billing': kode_billing,
                        'nama_barang': nama_barang,
                        'dpp': dpp,
                        'row_index': idx
                    })
            except Exception as e:
                continue
        
        return retur_list
    
    except Exception as e:
        raise Exception(f"Error processing Excel: {str(e)}")
