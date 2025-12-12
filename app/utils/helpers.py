import os
import uuid
from werkzeug.utils import secure_filename
from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename, image_only=False):
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    if image_only:
        return ext in ALLOWED_IMAGE_EXTENSIONS
    return ext in ALLOWED_EXTENSIONS

def save_upload_file(file, upload_folder, resize=None):
    """
    Save uploaded file with unique filename
    
    Args:
        file: FileStorage object
        upload_folder: Path to upload directory
        resize: Tuple (width, height) to resize image, or None
    
    Returns:
        Filename of saved file, or None if error
    """
    if file and allowed_file(file.filename):
        # Generate unique filename
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(upload_folder, filename)
        
        # Save file
        file.save(filepath)
        
        # Resize image if specified
        if resize and ext in ALLOWED_IMAGE_EXTENSIONS:
            try:
                img = Image.open(filepath)
                img.thumbnail(resize, Image.Resampling.LANCZOS)
                img.save(filepath, optimize=True, quality=85)
            except Exception as e:
                print(f"Error resizing image: {e}")
        
        return filename
    return None

def delete_file(filename, upload_folder):
    """Delete file from upload folder"""
    try:
        filepath = os.path.join(upload_folder, filename)
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
    except Exception as e:
        print(f"Error deleting file: {e}")
    return False

def format_date(date, format='%d %B %Y'):
    """Format datetime object to string"""
    if date:
        return date.strftime(format)
    return ''

def generate_slug(text):
    """Generate URL-friendly slug from text"""
    import re
    text = text.lower()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    text = re.sub(r'^-+|-+$', '', text)
    return text
