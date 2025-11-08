"""
Email parser module for .eml and .msg files.
Extracts metadata including subject, sender, date, and attachments.
"""

import os
import email
from email import policy
from email.parser import BytesParser
from datetime import datetime
from typing import Dict, List, Optional
import hashlib


class EmailMetadata:
    """Represents metadata extracted from an email."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.filename = os.path.basename(filepath)
        self.subject: Optional[str] = None
        self.sender: Optional[str] = None
        self.recipient: Optional[str] = None
        self.date: Optional[datetime] = None
        self.attachments: List[str] = []
        self.body: str = ""
        self.content_hash: Optional[str] = None
        self.size: int = 0

    def to_dict(self) -> Dict:
        """Convert metadata to dictionary."""
        return {
            'filepath': self.filepath,
            'filename': self.filename,
            'subject': self.subject,
            'sender': self.sender,
            'recipient': self.recipient,
            'date': self.date.isoformat() if self.date else None,
            'attachments': self.attachments,
            'content_hash': self.content_hash,
            'size': self.size
        }


class EmailParser:
    """Parser for email files (.eml and .msg)."""

    def __init__(self):
        self.supported_formats = ['.eml', '.msg']

    def parse_file(self, filepath: str) -> Optional[EmailMetadata]:
        """
        Parse an email file and extract metadata.

        Args:
            filepath: Path to the email file

        Returns:
            EmailMetadata object or None if parsing fails
        """
        if not os.path.exists(filepath):
            print(f"Warning: File not found: {filepath}")
            return None

        ext = os.path.splitext(filepath)[1].lower()

        if ext == '.eml':
            return self._parse_eml(filepath)
        elif ext == '.msg':
            return self._parse_msg(filepath)
        else:
            print(f"Warning: Unsupported file format: {ext}")
            return None

    def _parse_eml(self, filepath: str) -> Optional[EmailMetadata]:
        """Parse .eml file format."""
        try:
            metadata = EmailMetadata(filepath)
            metadata.size = os.path.getsize(filepath)

            with open(filepath, 'rb') as f:
                msg = BytesParser(policy=policy.default).parse(f)

            # Extract basic headers
            metadata.subject = self._decode_header(msg.get('subject', ''))
            metadata.sender = self._decode_header(msg.get('from', ''))
            metadata.recipient = self._decode_header(msg.get('to', ''))

            # Parse date
            date_str = msg.get('date')
            if date_str:
                metadata.date = email.utils.parsedate_to_datetime(date_str)

            # Extract body
            metadata.body = self._extract_body(msg)

            # Extract attachments
            metadata.attachments = self._extract_attachments(msg)

            # Generate content hash for duplicate detection
            metadata.content_hash = self._generate_content_hash(
                metadata.subject, metadata.sender, metadata.body
            )

            return metadata

        except Exception as e:
            print(f"Error parsing {filepath}: {str(e)}")
            return None

    def _parse_msg(self, filepath: str) -> Optional[EmailMetadata]:
        """Parse .msg file format (Outlook)."""
        try:
            import extract_msg

            metadata = EmailMetadata(filepath)
            metadata.size = os.path.getsize(filepath)

            msg = extract_msg.Message(filepath)

            # Extract basic information
            metadata.subject = msg.subject or ''
            metadata.sender = msg.sender or ''
            metadata.recipient = msg.to or ''

            # Parse date
            if msg.date:
                try:
                    # extract_msg returns a datetime object
                    metadata.date = msg.date
                except:
                    pass

            # Extract body
            metadata.body = msg.body or ''

            # Extract attachments
            if msg.attachments:
                metadata.attachments = [att.longFilename or att.shortFilename
                                       for att in msg.attachments]

            # Generate content hash
            metadata.content_hash = self._generate_content_hash(
                metadata.subject, metadata.sender, metadata.body
            )

            msg.close()
            return metadata

        except ImportError:
            print("Error: extract-msg library not installed. Install with: pip install extract-msg")
            return None
        except Exception as e:
            print(f"Error parsing {filepath}: {str(e)}")
            return None

    def _decode_header(self, header: str) -> str:
        """Decode email header safely."""
        if not header:
            return ''

        if isinstance(header, str):
            return header

        # Handle encoded headers
        try:
            decoded_parts = email.header.decode_header(header)
            result = []
            for content, encoding in decoded_parts:
                if isinstance(content, bytes):
                    result.append(content.decode(encoding or 'utf-8', errors='ignore'))
                else:
                    result.append(str(content))
            return ' '.join(result)
        except:
            return str(header)

    def _extract_body(self, msg) -> str:
        """Extract email body text."""
        body = ""

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = str(part.get('Content-Disposition', ''))

                # Skip attachments
                if 'attachment' in disposition:
                    continue

                # Extract text
                if content_type == 'text/plain':
                    try:
                        body = part.get_content()
                        break
                    except:
                        pass
                elif content_type == 'text/html' and not body:
                    try:
                        body = part.get_content()
                    except:
                        pass
        else:
            try:
                body = msg.get_content()
            except:
                pass

        return body[:5000]  # Limit body size for hash generation

    def _extract_attachments(self, msg) -> List[str]:
        """Extract attachment filenames from email."""
        attachments = []

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_maintype() == 'multipart':
                    continue

                disposition = str(part.get('Content-Disposition', ''))
                filename = part.get_filename()

                if disposition and 'attachment' in disposition and filename:
                    attachments.append(self._decode_header(filename))

        return attachments

    def _generate_content_hash(self, subject: str, sender: str, body: str) -> str:
        """Generate hash for duplicate detection."""
        content = f"{subject}|{sender}|{body}".encode('utf-8', errors='ignore')
        return hashlib.md5(content).hexdigest()
