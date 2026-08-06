#!/usr/bin/env python3
"""
Direct API test without requests library to avoid conflicts
"""

import os
import traceback
from werkzeug.datastructures import FileStorage
from werkzeug.test import Client
from werkzeug.wrappers import Response
from api import app

def test_upload_directly():
    """Test upload endpoint directly"""
    print("🔍 Testing API Upload Directly...")
    
    try:
        # Create test client
        client = Client(app, Response)
        
        # Read CSV file
        with open('sample_inventory.csv', 'rb') as f:
            csv_data = f.read()
        
        # Create file-like object
        file_obj = FileStorage(
            stream=open('sample_inventory.csv', 'rb'),
            filename='sample_inventory.csv',
            content_type='text/csv'
        )
        
        # Test the upload
        response = client.post('/api/upload-csv', 
                             data={'csvFile': file_obj})
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Data: {response.get_data(as_text=True)[:500]}...")
        
        if response.status_code == 200:
            print("✅ Upload successful!")
        else:
            print("❌ Upload failed")
            
    except Exception as e:
        print(f"❌ Test error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    test_upload_directly()
