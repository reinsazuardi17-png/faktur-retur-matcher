import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import os

def generate_output_excel(hasil_matching):
    """
    Generate Excel output dengan formatting
    """
    try:
        # Create DataFrame
        df = pd.DataFrame(hasil_matching)
        
        # Reorder columns
        columns_order = [
            'kode_billing',
            'nama_barang_retur',
            'dpp_retur',
            'nomor_faktur',
            'nama_barang_faktur',
            'harga_satuan_faktur',
            'jumlah_barang_faktur',
            'diskon_faktur',
            'dpp_faktur',
            'tanggal_faktur',
            'status',
            'catatan'
        ]
        
        df = df[columns_order]
        
        # Rename columns for output
        df.columns = [
            'Kode Billing',
            'Nama Barang Retur',
            'DPP Retur',
            'Nomor Faktur Pajak',
            'Nama Barang Faktur',
            'Harga Satuan Faktur',
            'Jumlah Barang Faktur',
            'Diskon Faktur',
            'DPP Faktur',
            'Tanggal Faktur',
            'Status',
            'Catatan'
        ]
        
        # Create Excel file
        output_path = f"hasil_matching_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # Write to Excel with formatting
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Matching Result', index=False)
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Matching Result']
            
            # Define styles
            header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=11)
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Format header
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                cell.border = border
            
            # Format data cells
            for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row):
                for cell in row:
                    cell.border = border
                    cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
                    
                    # Color code status
                    if cell.column == 11:  # Status column
                        if 'Matched' in str(cell.value):
                            if 'Not' in str(cell.value):
                                cell.fill = PatternFill(start_color='F8CBAD', end_color='F8CBAD', fill_type='solid')
                            else:
                                cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
                        elif 'Partial' in str(cell.value):
                            cell.fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
            
            # Set column widths
            worksheet.column_dimensions['A'].width = 15
            worksheet.column_dimensions['B'].width = 25
            worksheet.column_dimensions['C'].width = 15
            worksheet.column_dimensions['D'].width = 20
            worksheet.column_dimensions['E'].width = 25
            worksheet.column_dimensions['F'].width = 18
            worksheet.column_dimensions['G'].width = 18
            worksheet.column_dimensions['H'].width = 15
            worksheet.column_dimensions['I'].width = 15
            worksheet.column_dimensions['J'].width = 15
            worksheet.column_dimensions['K'].width = 15
            worksheet.column_dimensions['L'].width = 30
            
            # Set header row height
            worksheet.row_dimensions[1].height = 30
            
            # Auto-adjust row heights
            for row in worksheet.iter_rows():
                worksheet.row_dimensions[row[0].row].height = None
        
        return output_path
    
    except Exception as e:
        raise Exception(f"Error generating Excel: {str(e)}")
