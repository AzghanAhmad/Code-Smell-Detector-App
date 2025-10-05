from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import traceback
import sys
import socket
from pathlib import Path

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Create uploads folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Add CORS headers
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

@app.route('/')
def index():
    try:
        return render_template('code_smell_detector_frontend.html')
    except Exception as e:
        # If template not found, serve directly
        try:
            with open('code_smell_detector_frontend.html', 'r', encoding='utf-8') as f:
                return f.read()
        except:
            return f"Error: Could not find HTML file. Make sure code_smell_detector_frontend.html exists.", 500

@app.route('/test', methods=['GET'])
def test():
    return jsonify({
        'status': 'ok',
        'message': 'Server is running',
        'python_version': sys.version
    }), 200

@app.route('/analyze', methods=['POST', 'OPTIONS'])
def analyze():
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    filepath = None
    
    try:
        print("\n" + "="*50)
        print("=== ANALYSIS REQUEST RECEIVED ===")
        print("="*50)
        
        # Debug: Print all form data and files
        print(f"Form keys: {list(request.form.keys())}")
        print(f"Files keys: {list(request.files.keys())}")
        
        # Check if file exists in request
        if 'file' not in request.files:
            error_msg = 'No file provided'
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        file = request.files['file']
        print(f"File received: {file.filename}")
        print(f"File content type: {file.content_type}")
        
        if file.filename == '':
            error_msg = 'No file selected'
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        if not file.filename.endswith('.py'):
            error_msg = 'Only Python (.py) files are allowed'
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Get configuration
        config_data = request.form.get('config')
        if not config_data:
            error_msg = 'No configuration provided'
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        print(f"Config data received (first 100 chars): {config_data[:100]}")
        
        # Parse configuration
        try:
            config = json.loads(config_data)
            print(f"Config parsed successfully")
            print(f"Enabled smells: {[k for k, v in config.get('smells', {}).items() if v.get('enabled')]}")
        except json.JSONDecodeError as e:
            error_msg = f'Invalid configuration format: {str(e)}'
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Save uploaded file
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        print(f"File saved to: {filepath}")
        print(f"File size: {os.path.getsize(filepath)} bytes")
        
        # Import and run analysis
        print("Importing CodeSmellDetector...")
        try:
            from CodeSmellDetector import CodeSmellDetector, generate_report
            print("CodeSmellDetector imported successfully")
        except ImportError as e:
            error_msg = f"Could not import CodeSmellDetector: {str(e)}"
            print(f"ERROR: {error_msg}")
            return jsonify({'error': error_msg}), 500
        
        # Create detector config
        detector_config = {'smells': config['smells']}
        
        # Run analysis
        print("Creating detector instance...")
        detector = CodeSmellDetector(detector_config)
        
        print(f"Analyzing file: {filepath}")
        reports = detector.analyze_file(filepath)
        print(f"Analysis complete. Found {len(reports)} issues")
        
        # Get active smells
        active_smells = {smell for smell, cfg in config['smells'].items() 
                        if cfg.get('enabled', False)}
        print(f"Active smells: {active_smells}")
        
        # Generate report
        report_text = generate_report(reports, active_smells)
        
        # Format results
        results = {
            'success': True,
            'filename': filename,
            'total_issues': len(reports),
            'report_text': report_text,
            'issues': []
        }
        
        # Process each report
        for idx, report in enumerate(reports):
            print(f"Processing issue {idx + 1}: {report.smell_type}")
            
            # Debug: Print available attributes
            if idx == 0:
                print(f"Report attributes: {dir(report)}")
            
            # Build location string from available attributes
            location = ""
            if hasattr(report, 'file_path'):
                location = f"File: {report.file_path}"
            if hasattr(report, 'line_number'):
                location += f", Line: {report.line_number}" if location else f"Line: {report.line_number}"
            elif hasattr(report, 'line'):
                location += f", Line: {report.line}" if location else f"Line: {report.line}"
            if hasattr(report, 'class_name'):
                location += f", Class: {report.class_name}" if location else f"Class: {report.class_name}"
            if hasattr(report, 'method_name'):
                location += f", Method: {report.method_name}" if location else f"Method: {report.method_name}"
            elif hasattr(report, 'function_name'):
                location += f", Function: {report.function_name}" if location else f"Function: {report.function_name}"
            
            # If no location info, use smell type
            if not location:
                location = f"{report.smell_type} detected"
            
            issue = {
                'smell_type': report.smell_type,
                'severity': report.severity if hasattr(report, 'severity') else 'Medium',
                'location': location,
                'message': report.message if hasattr(report, 'message') else str(report),
                'suggestion': getattr(report, 'suggestion', ''),
                'code_snippet': getattr(report, 'code_snippet', '')
            }
            results['issues'].append(issue)
        
        print(f"Returning {len(results['issues'])} issues to frontend")
        print("="*50 + "\n")
        
        # Clean up
        try:
            if filepath and os.path.exists(filepath):
                os.remove(filepath)
                print(f"Cleaned up file: {filepath}")
        except Exception as e:
            print(f"Warning: Could not delete file: {e}")
        
        return jsonify(results), 200
    
    except Exception as e:
        error_msg = str(e)
        error_trace = traceback.format_exc()
        
        print("\n" + "="*50)
        print("=== ERROR OCCURRED ===")
        print("="*50)
        print(f"Error: {error_msg}")
        print(f"Traceback:\n{error_trace}")
        print("="*50 + "\n")
        
        # Clean up on error
        try:
            if filepath and os.path.exists(filepath):
                os.remove(filepath)
        except:
            pass
        
        return jsonify({
            'error': error_msg,
            'details': error_trace if app.debug else 'Enable debug mode for details'
        }), 500

def find_free_port(start_port=5000, max_attempts=10):
    """Find an available port starting from start_port"""
    for port in range(start_port, start_port + max_attempts):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(('127.0.0.1', port))
            sock.close()
            return port
        except OSError:
            continue
    return None

if __name__ == '__main__':
    print("\n" + "="*50)
    print("CODE SMELL DETECTOR - Flask Server")
    print("="*50)
    
    # Find available port
    port = find_free_port(5000, 20)
    
    if port is None:
        print("❌ ERROR: Could not find available port between 5000-5020")
        print("Please close other applications using these ports")
        sys.exit(1)
    
    print(f"✅ Found available port: {port}")
    print(f"Server starting on http://127.0.0.1:{port}")
    print(f"Python version: {sys.version}")
    print(f"Upload folder: {os.path.abspath(app.config['UPLOAD_FOLDER'])}")
    print("="*50)
    
    # Check if CodeSmellDetector exists
    try:
        from CodeSmellDetector import CodeSmellDetector
        print("✅ CodeSmellDetector module found")
    except ImportError as e:
        print(f"⚠️ WARNING: CodeSmellDetector module not found: {e}")
        print("Make sure CodeSmellDetector.py is in the same directory")
    
    # Check if HTML file exists
    html_locations = [
        'templates/code_smell_detector_frontend.html',
        'code_smell_detector_frontend.html'
    ]
    html_found = False
    for location in html_locations:
        if os.path.exists(location):
            print(f"✅ HTML file found at: {location}")
            html_found = True
            break
    
    if not html_found:
        print("⚠️ WARNING: code_smell_detector_frontend.html not found")
        print("Expected locations:", html_locations)
    
    print("\nPress Ctrl+C to stop the server")
    print("="*50 + "\n")
    
    try:
        app.run(debug=True, port=port, host='127.0.0.1', use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n" + "="*50)
        print("Server stopped by user")
        print("="*50)
    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        print(traceback.format_exc())