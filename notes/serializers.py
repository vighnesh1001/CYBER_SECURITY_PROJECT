from rest_framework import serializers
from .models import Note
import bleach
import os

# Whitelist of safe MIME types mapped to their allowed extensions
ALLOWED_MIME_TYPES = {
    'image/jpeg': ['.jpg', '.jpeg'],
    'image/png':  ['.png'],
    'application/pdf': ['.pdf'],
}

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class NoteSerializer(serializers.ModelSerializer):
    title = serializers.CharField(max_length=255)
    content = serializers.CharField(max_length=10000)  # Strict character limit
    # file_attachment is optional; read_only on retrieve so URL is returned
    file_attachment = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = Note
        fields = ('id', 'title', 'content', 'owner', 'created_at', 'updated_at', 'file_attachment')
        read_only_fields = ('id', 'owner', 'created_at', 'updated_at')

    def validate_content(self, value):
        # Sanitize HTML input to prevent XSS
        return bleach.clean(value)

    def validate_title(self, value):
        return bleach.clean(value)

    def validate_file_attachment(self, file):
        """
        Three-layer file upload validation:
          1. Size ceiling  — reject files > 5 MB.
          2. Extension whitelist — reject disallowed extensions.
          3. MIME-type verification — read the actual file magic bytes to
             prevent extension-spoofing (e.g., exploit.py renamed to exploit.png).
        """
        if file is None:
            return file

        # --- Layer 1: Size check ---
        if file.size > MAX_UPLOAD_SIZE_BYTES:
            raise serializers.ValidationError(
                f"File too large. Maximum allowed size is 5 MB. "
                f"Your file is {file.size / (1024 * 1024):.1f} MB."
            )

        # --- Layer 2: Extension whitelist ---
        ext = os.path.splitext(file.name)[1].lower()
        allowed_extensions = [e for exts in ALLOWED_MIME_TYPES.values() for e in exts]
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                f"File extension '{ext}' is not allowed. "
                f"Allowed types: {', '.join(allowed_extensions)}."
            )

        # --- Layer 3: MIME-type / magic-bytes verification ---
        # Read the first 2048 bytes to detect real content type without
        # trusting the browser-supplied content_type header.
        file.seek(0)
        header = file.read(2048)
        file.seek(0)  # Reset so Django can still save the file

        detected_mime = _detect_mime(header)

        if detected_mime not in ALLOWED_MIME_TYPES:
            raise serializers.ValidationError(
                f"File content does not match an allowed type. "
                f"Detected: '{detected_mime}'. "
                f"Allowed MIME types: {', '.join(ALLOWED_MIME_TYPES.keys())}."
            )

        # Cross-check: the detected MIME type must also match the declared extension
        if ext not in ALLOWED_MIME_TYPES[detected_mime]:
            raise serializers.ValidationError(
                f"File content ('{detected_mime}') does not match the declared "
                f"extension ('{ext}'). Possible extension spoofing detected."
            )

        return file


def _detect_mime(header: bytes) -> str:
    """
    Detect MIME type from magic bytes without requiring python-magic/libmagic.
    Covers JPEG, PNG, and PDF — the only types we allow.
    Falls back to 'application/octet-stream' for unknown content.
    """
    if header[:2] == b'\xff\xd8':
        return 'image/jpeg'
    if header[:8] == b'\x89PNG\r\n\x1a\n':
        return 'image/png'
    if header[:4] == b'%PDF':
        return 'application/pdf'
    return 'application/octet-stream'
