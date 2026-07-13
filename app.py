import streamlit as st
import pandas as pd
import os
from modules.pdf_parser import extract_faktur_data
from modules.excel_processor import extract_retur_data
from modules.matcher import match_retur_to_faktur
from modules.output_generator import generate_output_excel

st.set_page_config(page_title="Faktur Retur Matcher", layout="wide")

st.title("📊 Faktur Retur Matcher")
st.markdown("---")

st.markdown("""
### Cara Penggunaan:
1. Upload multiple PDF Faktur Pajak
2. Upload file Excel Retur Pajak
3. System akan otomatis matching dan generate hasil
""")

st.markdown("---")

# Sidebar untuk upload files
with st.sidebar:
    st.header("📁 Upload Files")
    
    # Upload PDF Faktur
    st.subheader("1. Upload PDF Faktur Pajak")
    pdf_files = st.file_uploader(
        "Pilih PDF Faktur Pajak (bisa multiple)",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_upload"
    )
    
    # Upload Excel Retur
    st.subheader("2. Upload Excel Retur")
    excel_file = st.file_uploader(
        "Pilih file Excel Retur",
        type=["xlsx", "xls"],
        key="excel_upload"
    )
    
    process_button = st.button("🚀 Process & Match", use_container_width=True)

# Main content area
if process_button:
    if not pdf_files:
        st.error("❌ Harap upload minimal 1 file PDF Faktur Pajak")
    elif not excel_file:
        st.error("❌ Harap upload file Excel Retur")
    else:
        try:
            with st.spinner("📖 Processing PDF Faktur Pajak..."):
                # Extract data dari PDF
                faktur_list = []
                for pdf_file in pdf_files:
                    pdf_data = extract_faktur_data(pdf_file)
                    faktur_list.extend(pdf_data)
                
                st.success(f"✅ Berhasil extract {len(faktur_list)} invoice dari {len(pdf_files)} file PDF")
                
                # Display extracted faktur data
                with st.expander("📋 Preview Data Faktur Pajak"):
                    faktur_df = pd.DataFrame(faktur_list)
                    st.dataframe(faktur_df, use_container_width=True)
            
            with st.spinner("📊 Processing Excel Retur..."):
                # Extract data dari Excel
                retur_data = extract_retur_data(excel_file)
                st.success(f"✅ Berhasil extract {len(retur_data)} retur")
                
                # Display extracted retur data
                with st.expander("📋 Preview Data Retur"):
                    retur_df = pd.DataFrame(retur_data)
                    st.dataframe(retur_df, use_container_width=True)
            
            with st.spinner("🔗 Matching Retur ke Faktur..."):
                # Matching logic
                hasil_matching = match_retur_to_faktur(retur_data, faktur_list)
                st.success(f"✅ Selesai matching")
                
                # Display hasil matching
                with st.expander("✅ Preview Hasil Matching", expanded=True):
                    hasil_df = pd.DataFrame(hasil_matching)
                    st.dataframe(hasil_df, use_container_width=True)
            
            with st.spinner("📝 Generating Excel Output..."):
                # Generate output Excel
                output_file = generate_output_excel(hasil_matching)
                
                # Provide download button
                with open(output_file, "rb") as f:
                    excel_data = f.read()
                
                st.success("✅ Excel berhasil dibuat!")
                st.download_button(
                    label="⬇️ Download Hasil Excel",
                    data=excel_data,
                    file_name="hasil_matching_faktur_retur.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
                
                # Cleanup temp file
                os.remove(output_file)
        
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            import traceback
            st.error(traceback.format_exc())

else:
    st.info("👉 Silakan upload file di sidebar untuk memulai")
