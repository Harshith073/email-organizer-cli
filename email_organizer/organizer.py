"""
Email organizer module for categorizing and organizing emails.
Supports organizing by sender, date, topic, and custom rules.
"""

import os
import shutil
import re
from typing import List, Dict, Set
from collections import defaultdict
from datetime import datetime
from .parser import EmailMetadata


class EmailOrganizer:
    """Organizes emails into folders based on various criteria."""

    def __init__(self, output_dir: str = "organized_emails"):
        self.output_dir = output_dir
        self.emails: List[EmailMetadata] = []
        self.duplicates: Dict[str, List[EmailMetadata]] = defaultdict(list)

    def add_email(self, email: EmailMetadata):
        """Add an email to the organizer."""
        if email:
            self.emails.append(email)

    def organize_by_sender(self, copy_files: bool = True) -> Dict[str, List[EmailMetadata]]:
        """
        Organize emails by sender.

        Args:
            copy_files: If True, copy email files to organized folders

        Returns:
            Dictionary mapping sender to list of emails
        """
        organized = defaultdict(list)

        for email in self.emails:
            sender = self._sanitize_folder_name(email.sender or "unknown")
            organized[sender].append(email)

        if copy_files:
            self._copy_to_folders(organized, "by_sender")

        return dict(organized)

    def organize_by_date(self, copy_files: bool = True) -> Dict[str, List[EmailMetadata]]:
        """
        Organize emails by date (YYYY-MM format).

        Args:
            copy_files: If True, copy email files to organized folders

        Returns:
            Dictionary mapping date to list of emails
        """
        organized = defaultdict(list)

        for email in self.emails:
            if email.date:
                date_key = email.date.strftime("%Y-%m")
            else:
                date_key = "unknown_date"
            organized[date_key].append(email)

        if copy_files:
            self._copy_to_folders(organized, "by_date")

        return dict(organized)

    def organize_by_topic(self, keywords: Dict[str, List[str]], copy_files: bool = True) -> Dict[str, List[EmailMetadata]]:
        """
        Organize emails by topic based on keywords in subject/body.

        Args:
            keywords: Dictionary mapping topic name to list of keywords
            copy_files: If True, copy email files to organized folders

        Returns:
            Dictionary mapping topic to list of emails
        """
        organized = defaultdict(list)

        for email in self.emails:
            subject = (email.subject or "").lower()
            body = (email.body or "").lower()
            content = f"{subject} {body}"

            matched = False
            for topic, topic_keywords in keywords.items():
                if any(keyword.lower() in content for keyword in topic_keywords):
                    organized[topic].append(email)
                    matched = True
                    break

            if not matched:
                organized["uncategorized"].append(email)

        if copy_files:
            self._copy_to_folders(organized, "by_topic")

        return dict(organized)

    def organize_by_has_attachments(self, copy_files: bool = True) -> Dict[str, List[EmailMetadata]]:
        """
        Organize emails by whether they have attachments.

        Args:
            copy_files: If True, copy email files to organized folders

        Returns:
            Dictionary with 'with_attachments' and 'without_attachments' keys
        """
        organized = {
            "with_attachments": [],
            "without_attachments": []
        }

        for email in self.emails:
            if email.attachments:
                organized["with_attachments"].append(email)
            else:
                organized["without_attachments"].append(email)

        if copy_files:
            self._copy_to_folders(organized, "by_attachments")

        return organized

    def filter_by_keywords(self, keywords: List[str], search_body: bool = False) -> List[EmailMetadata]:
        """
        Filter emails by keywords in subject (and optionally body).

        Args:
            keywords: List of keywords to search for
            search_body: If True, also search in email body

        Returns:
            List of matching emails
        """
        matching_emails = []

        for email in self.emails:
            subject = (email.subject or "").lower()
            content = subject

            if search_body:
                body = (email.body or "").lower()
                content = f"{subject} {body}"

            if any(keyword.lower() in content for keyword in keywords):
                matching_emails.append(email)

        return matching_emails

    def filter_by_sender(self, senders: List[str]) -> List[EmailMetadata]:
        """
        Filter emails by sender(s).

        Args:
            senders: List of sender email addresses or names

        Returns:
            List of matching emails
        """
        matching_emails = []

        for email in self.emails:
            sender = (email.sender or "").lower()
            if any(s.lower() in sender for s in senders):
                matching_emails.append(email)

        return matching_emails

    def filter_by_date_range(self, start_date: datetime = None, end_date: datetime = None) -> List[EmailMetadata]:
        """
        Filter emails by date range.

        Args:
            start_date: Start date (inclusive)
            end_date: End date (inclusive)

        Returns:
            List of matching emails
        """
        matching_emails = []

        for email in self.emails:
            if not email.date:
                continue

            if start_date and email.date < start_date:
                continue

            if end_date and email.date > end_date:
                continue

            matching_emails.append(email)

        return matching_emails

    def _copy_to_folders(self, organized: Dict[str, List[EmailMetadata]], category: str):
        """Copy email files to organized folder structure."""
        base_path = os.path.join(self.output_dir, category)

        for folder_name, emails in organized.items():
            folder_path = os.path.join(base_path, self._sanitize_folder_name(folder_name))
            os.makedirs(folder_path, exist_ok=True)

            for email in emails:
                if os.path.exists(email.filepath):
                    dest_path = os.path.join(folder_path, email.filename)

                    # Handle duplicate filenames
                    counter = 1
                    while os.path.exists(dest_path):
                        name, ext = os.path.splitext(email.filename)
                        dest_path = os.path.join(folder_path, f"{name}_{counter}{ext}")
                        counter += 1

                    try:
                        shutil.copy2(email.filepath, dest_path)
                    except Exception as e:
                        print(f"Error copying {email.filepath}: {e}")

    def _sanitize_folder_name(self, name: str) -> str:
        """Sanitize folder name by removing invalid characters."""
        # Remove email brackets and clean up
        name = re.sub(r'[<>]', '', name)

        # Extract email address if present
        email_match = re.search(r'[\w\.-]+@[\w\.-]+', name)
        if email_match:
            name = email_match.group(0)

        # Remove invalid filename characters
        name = re.sub(r'[<>:"/\\|?*]', '_', name)

        # Limit length
        name = name[:100]

        return name.strip() or "unknown"
