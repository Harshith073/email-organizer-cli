"""
Duplicate detection module for identifying duplicate emails.
"""

import os
from typing import List, Dict, Set, Tuple
from collections import defaultdict
from .parser import EmailMetadata


class DuplicateDetector:
    """Detects duplicate emails based on various criteria."""

    def __init__(self):
        self.emails: List[EmailMetadata] = []
        self.duplicates: Dict[str, List[EmailMetadata]] = defaultdict(list)

    def add_email(self, email: EmailMetadata):
        """Add an email for duplicate detection."""
        if email:
            self.emails.append(email)

    def detect_by_content_hash(self) -> Dict[str, List[EmailMetadata]]:
        """
        Detect duplicates by content hash (subject + sender + body).

        Returns:
            Dictionary mapping hash to list of duplicate emails
        """
        hash_map = defaultdict(list)

        for email in self.emails:
            if email.content_hash:
                hash_map[email.content_hash].append(email)

        # Only keep groups with duplicates (2+ emails)
        duplicates = {
            hash_key: emails
            for hash_key, emails in hash_map.items()
            if len(emails) > 1
        }

        self.duplicates = duplicates
        return duplicates

    def detect_by_subject_sender(self) -> Dict[str, List[EmailMetadata]]:
        """
        Detect duplicates by subject and sender combination.

        Returns:
            Dictionary mapping subject-sender key to list of duplicate emails
        """
        key_map = defaultdict(list)

        for email in self.emails:
            key = f"{email.subject}||{email.sender}"
            key_map[key].append(email)

        duplicates = {
            key: emails
            for key, emails in key_map.items()
            if len(emails) > 1
        }

        return duplicates

    def get_duplicate_statistics(self) -> Dict:
        """
        Get statistics about duplicates.

        Returns:
            Dictionary with duplicate statistics
        """
        if not self.duplicates:
            self.detect_by_content_hash()

        total_emails = len(self.emails)
        duplicate_groups = len(self.duplicates)
        total_duplicates = sum(len(group) for group in self.duplicates.values())
        unique_emails = total_emails - total_duplicates + duplicate_groups

        return {
            'total_emails': total_emails,
            'unique_emails': unique_emails,
            'duplicate_groups': duplicate_groups,
            'total_duplicates': total_duplicates,
            'space_wasted': self._calculate_wasted_space()
        }

    def get_duplicates_to_remove(self, keep: str = 'first') -> List[str]:
        """
        Get list of duplicate files to remove.

        Args:
            keep: Which duplicate to keep ('first', 'last', or 'largest')

        Returns:
            List of file paths that can be safely removed
        """
        if not self.duplicates:
            self.detect_by_content_hash()

        to_remove = []

        for emails in self.duplicates.values():
            if keep == 'first':
                # Keep the first one, remove the rest
                to_remove.extend([e.filepath for e in emails[1:]])
            elif keep == 'last':
                # Keep the last one, remove the rest
                to_remove.extend([e.filepath for e in emails[:-1]])
            elif keep == 'largest':
                # Keep the largest file, remove the rest
                sorted_emails = sorted(emails, key=lambda e: e.size, reverse=True)
                to_remove.extend([e.filepath for e in sorted_emails[1:]])

        return to_remove

    def remove_duplicates(self, keep: str = 'first', dry_run: bool = True) -> Tuple[int, List[str]]:
        """
        Remove duplicate email files.

        Args:
            keep: Which duplicate to keep ('first', 'last', or 'largest')
            dry_run: If True, don't actually delete files

        Returns:
            Tuple of (number of files removed, list of removed file paths)
        """
        to_remove = self.get_duplicates_to_remove(keep)
        removed = []

        for filepath in to_remove:
            if dry_run:
                removed.append(filepath)
            else:
                try:
                    os.remove(filepath)
                    removed.append(filepath)
                except Exception as e:
                    print(f"Error removing {filepath}: {e}")

        return len(removed), removed

    def _calculate_wasted_space(self) -> int:
        """Calculate total space wasted by duplicates in bytes."""
        wasted = 0

        for emails in self.duplicates.values():
            # All duplicates except one waste space
            wasted += sum(e.size for e in emails[1:])

        return wasted

    def format_wasted_space(self, bytes_size: int) -> str:
        """Format bytes into human-readable string."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
