import pandas as pd
import io
import json
from flask import send_file, current_app
from werkzeug.utils import secure_filename
import os

def export_to_excel(query_objects, columns, filename='export_data.xlsx'):
    """
    Export list of objects/dicts to Excel
    query_objects: List of dicts or objects
    columns: List of column names (headers)
    """
    # Convert objects to dicts if needed
    data = []
    for obj in query_objects:
        if hasattr(obj, 'to_dict'):
            data.append(obj.to_dict())
        elif isinstance(obj, dict):
            # Sort/Filter based on columns ? Or just dump?
            # Ideally filter keys based on columns input if columns provided
            # Let's assume input matches needed output or we process it before
            data.append(obj)
        else:
            # Try vars() or __dict__?
            try:
                data.append(vars(obj))
            except:
                data.append({})

    df = pd.DataFrame(data)
    
    # Filter columns if specified and exist
    if columns:
        # Check intersections
        valid_cols = [c for c in columns if c in df.columns]
        if valid_cols:
            df = df[valid_cols]

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    
    output.seek(0)
    return output

def export_to_csv(query_objects, columns):
    data = []
    for obj in query_objects:
        if hasattr(obj, 'to_dict'):
            data.append(obj.to_dict())
        elif isinstance(obj, dict):
            data.append(obj)
        else:
             try:
                data.append(vars(obj))
             except:
                data.append({})

    df = pd.DataFrame(data)
    if columns:
        valid_cols = [c for c in columns if c in df.columns]
        if valid_cols:
            df = df[valid_cols]
            
    output = io.BytesIO()
    df.to_csv(output, index=False)
    output.seek(0)
    return output

def export_to_json(query_objects):
    data = []
    for obj in query_objects:
        if hasattr(obj, 'to_dict'):
            data.append(obj.to_dict())
        elif isinstance(obj, dict):
            data.append(obj)
        else:
            # Handle datetime not serializable if vars() used
            pass
            
    # Use pandas to handle serialization easily (dates etc) -> No, pandas to_json is string.
    # We want bytes? Or string response?
    # Flask jsonify returns response.
    # Here we might want downloadable file?
    
    return json.dumps(data, default=str, indent=4)

def parse_import_file(file, expected_columns):
    """
    Parse uploaded file (Excel/CSV) and validate headers.
    Returns: (status, message, data/None)
    status: 'success', 'error', 'validation_error'
    message: String description
    data: DataFrame or Dict with 'valid_rows', 'invalid_rows', 'column_map'
    """
    if not file:
        return 'error', 'No file uploaded', None
        
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    try:
        if ext in ['xlsx', 'xls']:
            df = pd.read_excel(file)
        elif ext == 'csv':
            df = pd.read_csv(file)
        else:
            return 'error', 'Format file tidak didukung. Gunakan Excel atau CSV.', None
    except Exception as e:
        return 'error', f'Gagal membaca file: {str(e)}', None

    # Validate Columns
    file_columns = list(df.columns)
    missing_columns = [col for col in expected_columns if col not in file_columns]
    
    # If missing columns, return error or ask for mapping? 
    # For now: Strict Mode (Error if missing)
    if missing_columns:
        return 'validation_error', f'Kolom tidak sesuai. Hilang: {", ".join(missing_columns)}', {
            'file_columns': file_columns,
            'expected_columns': expected_columns,
            'missing': missing_columns
        }

    # Data Preview
    # Convert to records
    records = df.to_dict(orient='records')
    
    # Simple validation (e.g. required fields not empty)
    # This logic depends on model. 
    # We will pass raw records and let controller handle row-by-row validation or display preview.
    
    return 'success', 'File valid', {
        'columns': file_columns,
        'preview_data': records[:5], # First 5 rows for preview
        'total_rows': len(records),
        'full_data': records # Be careful with memory if large
    }
