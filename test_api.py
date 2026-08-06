from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
import pandas as pd
import traceback
from datetime import datetime
from werkzeug.utils import secure_filename
import uuid

# Simple Flask app for testing
app = Flask(__name__)
CORS(app)

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Test API is running'})

@app.route('/api/upload-csv', methods=['POST'])
def upload_csv():
    """Minimal CSV upload endpoint for debugging"""
    try:
        print("🔄 Starting CSV upload test...")
        
        # Check if file exists in request
        if 'csvFile' not in request.files:
            print("❌ No csvFile in request.files")
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['csvFile']
        print(f"📁 File received: {file.filename}")
        
        if file.filename == '':
            print("❌ Empty filename")
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            print("❌ Invalid file type")
            return jsonify({'success': False, 'error': 'Invalid file type'}), 400
        
        # Save file
        session_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        temp_file_path = os.path.join(tempfile.gettempdir(), f"{session_id}_{filename}")
        
        print(f"📁 Saving to: {temp_file_path}")
        file.save(temp_file_path)
        print("✅ File saved successfully")
        
        # Try to read CSV
        try:
            df = pd.read_csv(temp_file_path)
            print(f"📊 CSV read successfully: {df.shape}")
            print(f"📊 Columns: {list(df.columns)}")
            
            # Basic response
            response = {
                'success': True,
                'message': 'CSV uploaded and processed successfully',
                'sessionId': session_id,
                'data': {
                    'totalRows': len(df),
                    'totalColumns': len(df.columns),
                    'columns': list(df.columns),
                    'preview': df.head().to_dict('records')
                }
            }
            
            print("🎉 Processing completed successfully!")
            return jsonify(response)
            
        except Exception as csv_error:
            print(f"❌ CSV processing error: {str(csv_error)}")
            return jsonify({
                'success': False, 
                'error': f'CSV processing failed: {str(csv_error)}'
            }), 500
            
        finally:
            # Clean up
            try:
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
                    print("🧹 Temporary file cleaned up")
            except Exception as cleanup_error:
                print(f"⚠️ Cleanup warning: {cleanup_error}")
                
    except Exception as e:
        print(f"❌ Upload error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False, 
            'error': f'Upload failed: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
