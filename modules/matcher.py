from difflib import SequenceMatcher
from collections import defaultdict

def similarity(a, b):
    """
    Calculate similarity between two strings (0-1)
    """
    return SequenceMatcher(None, str(a).lower(), str(b).lower()).ratio()


def match_retur_to_faktur(retur_data, faktur_list):
    """
    Match Retur ke Faktur Pajak dengan logic:
    1. Group by kode_billing
    2. Untuk setiap billing, cari faktur dengan barang matching terbanyak
    3. Validasi DPP tidak melebihi faktur
    4. Jika ada barang sisa, cari faktur lain
    
    Returns: list of matched results
    """
    
    hasil_matching = []
    
    # Group retur by kode_billing
    retur_by_billing = defaultdict(list)
    for retur in retur_data:
        retur_by_billing[retur['kode_billing']].append(retur)
    
    # Process each billing group
    for billing_code, retur_items in retur_by_billing.items():
        unmatched_items = retur_items.copy()
        used_fakturs = set()
        
        # Try to match each item to faktur
        while unmatched_items:
            best_faktur = None
            best_matches = []
            best_score = 0
            
            # Find best faktur for remaining items
            for faktur in faktur_list:
                if faktur['nomor_faktur'] in used_fakturs:
                    continue
                
                matches = []
                total_dpp_matched = 0
                
                for retur_item in unmatched_items:
                    sim = similarity(retur_item['nama_barang'], faktur['nama_barang'])
                    if sim > 0.7:  # Match threshold
                        total_dpp_matched += retur_item['dpp']
                        matches.append({
                            'retur_item': retur_item,
                            'similarity': sim
                        })
                
                # Score: number of matches, then validate DPP
                if matches and total_dpp_matched <= faktur['dpp']:
                    score = len(matches)
                    if score > best_score:
                        best_score = score
                        best_faktur = faktur
                        best_matches = matches
            
            # If no good match found, try partial match (even if DPP exceeds)
            if not best_faktur and unmatched_items:
                for faktur in faktur_list:
                    if faktur['nomor_faktur'] in used_fakturs:
                        continue
                    
                    matches = []
                    for retur_item in unmatched_items:
                        sim = similarity(retur_item['nama_barang'], faktur['nama_barang'])
                        if sim > 0.6:
                            matches.append({
                                'retur_item': retur_item,
                                'similarity': sim
                            })
                    
                    if matches:
                        score = len(matches)
                        if score > best_score:
                            best_score = score
                            best_faktur = faktur
                            best_matches = matches
            
            if best_faktur and best_matches:
                # Match found, add to results
                for match in best_matches:
                    status = "Matched"
                    catatan = f"Match similarity: {match['similarity']:.1%}"
                    
                    # Check DPP validation
                    total_matched_dpp = sum(m['retur_item']['dpp'] for m in best_matches)
                    if total_matched_dpp > best_faktur['dpp']:
                        status = "Partial - DPP Exceeds"
                        catatan += " | ⚠️ DPP retur melebihi faktur"
                    
                    hasil_matching.append({
                        'kode_billing': billing_code,
                        'nama_barang_retur': match['retur_item']['nama_barang'],
                        'dpp_retur': match['retur_item']['dpp'],
                        'nomor_faktur': best_faktur['nomor_faktur'],
                        'nama_barang_faktur': best_faktur['nama_barang'],
                        'harga_satuan_faktur': best_faktur['harga_satuan'],
                        'jumlah_barang_faktur': best_faktur['jumlah'],
                        'diskon_faktur': best_faktur['diskon'],
                        'dpp_faktur': best_faktur['dpp'],
                        'tanggal_faktur': best_faktur['tanggal'],
                        'status': status,
                        'catatan': catatan
                    })
                    
                    # Remove matched item from unmatched
                    unmatched_items.remove(match['retur_item'])
                
                # Mark faktur as used
                used_fakturs.add(best_faktur['nomor_faktur'])
            
            else:
                # No match found, mark as unmatched
                for retur_item in unmatched_items:
                    hasil_matching.append({
                        'kode_billing': billing_code,
                        'nama_barang_retur': retur_item['nama_barang'],
                        'dpp_retur': retur_item['dpp'],
                        'nomor_faktur': 'NOT FOUND',
                        'nama_barang_faktur': '-',
                        'harga_satuan_faktur': 0,
                        'jumlah_barang_faktur': 0,
                        'diskon_faktur': 0,
                        'dpp_faktur': 0,
                        'tanggal_faktur': '-',
                        'status': 'Not Matched',
                        'catatan': 'Barang tidak ditemukan di faktur atau DPP melebihi semua faktur'
                    })
                break
    
    return hasil_matching
