from flask import Flask, render_template, request, jsonify
import sys
import os
import zipfile

# Ensure Python can find your analyzer folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from analyzer.challenges import CHALLENGES  # <-- Challenge import
    from analyzer.languages import analyze_code as run_language_analysis, SUPPORTED_LANGUAGES
    from analyzer.languages.detect import detect_language, LANGUAGE_LABELS
    from analyzer.project_analyzer import analyze_project, ProjectTooLargeError, EXT_TO_LANG
except ImportError as e:
    print(f"CRITICAL ERROR: Make sure the 'analyzer' folder is in the same directory as app.py. Details: {e}")
    sys.exit(1)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB hard ceiling on any upload
# Preserve dict insertion order in JSON responses (Flask sorts keys
# alphabetically by default). The radar payload's 6 axes are built in a
# deliberate thematic order for the chart's angular layout — alphabetical
# sorting would silently scramble that layout on every response.
app.json.sort_keys = False

@app.errorhandler(413)
def handle_upload_too_large(e):
    return jsonify({'error': 'Upload exceeds the 10MB limit.'}), 413

@app.route('/')
def index():
    """Serves the main HTML page, passing the challenges dictionary to the frontend."""
    return render_template('index.html', challenges=CHALLENGES, languages=SUPPORTED_LANGUAGES, language_labels=LANGUAGE_LABELS)

@app.route('/api/analyze', methods=['POST'])
def analyze_code():
    """The API endpoint that the JavaScript frontend talks to."""
    data = request.get_json()
    raw_code = data.get('code', '').strip()
    requested_lang = data.get('language', 'auto')

    if not raw_code:
        return jsonify({'error': 'Payload empty. Please enter code.'}), 400

    try:
        profile = run_language_analysis(raw_code, requested_lang)

        if not profile:
            return jsonify({'error': 'Engine returned an empty profile.'}), 500

        return jsonify(profile)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/detect-language', methods=['POST'])
def detect_language_endpoint():
    """Lets the frontend live-preview the auto-detected language as the
    user types, before they commit to running the full analysis."""
    data = request.get_json()
    raw_code = data.get('code', '').strip()
    if not raw_code:
        return jsonify({'language': None, 'label': None})
    lang = detect_language(raw_code)
    return jsonify({'language': lang, 'label': LANGUAGE_LABELS.get(lang, lang.title())})

@app.route('/api/analyze-project', methods=['POST'])
def analyze_project_endpoint():
    """Accepts either a single source file or a .zip of a whole project.
    For a zip, every recognized source file is grouped by language, the
    dominant language's files are aggregated into one combined feature
    set, and that aggregate runs through the same scoring pipeline as a
    single pasted file — so a multi-file project gets one overall
    personality reading rather than a per-file breakdown."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file was uploaded.'}), 400

    upload = request.files['file']
    filename = upload.filename or ''
    if not filename:
        return jsonify({'error': 'No file was selected.'}), 400

    file_bytes = upload.read()
    if not file_bytes:
        return jsonify({'error': 'Uploaded file is empty.'}), 400

    is_zip = filename.lower().endswith('.zip')

    try:
        result = analyze_project(file_bytes, is_zip=is_zip, filename=filename)
    except ProjectTooLargeError as e:
        return jsonify({'error': str(e)}), 413
    except zipfile.BadZipFile:
        return jsonify({'error': 'That file is not a valid .zip archive.'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    if 'error' in result:
        return jsonify(result), 400

    return jsonify(result)

if __name__ == '__main__':
    # Runs the server locally
    print("🚀 Neural Code Analyzer starting on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)