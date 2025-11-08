"""
Statistics and reporting module for email analysis.
"""

import json
from typing import List, Dict
from collections import Counter, defaultdict
from datetime import datetime
from .parser import EmailMetadata


class EmailStatistics:
    """Generate statistics and reports about email collections."""

    def __init__(self, emails: List[EmailMetadata]):
        self.emails = emails

    def get_summary(self) -> Dict:
        """
        Get overall summary statistics.

        Returns:
            Dictionary with summary statistics
        """
        total_emails = len(self.emails)
        emails_with_dates = [e for e in self.emails if e.date]
        emails_with_attachments = [e for e in self.emails if e.attachments]

        summary = {
            'total_emails': total_emails,
            'emails_with_dates': len(emails_with_dates),
            'emails_with_attachments': len(emails_with_attachments),
            'total_attachments': sum(len(e.attachments) for e in self.emails),
            'total_size_bytes': sum(e.size for e in self.emails),
            'total_size_readable': self._format_bytes(sum(e.size for e in self.emails))
        }

        if emails_with_dates:
            dates = [e.date for e in emails_with_dates]
            summary['earliest_email'] = min(dates).isoformat()
            summary['latest_email'] = max(dates).isoformat()

        return summary

    def get_sender_statistics(self, top_n: int = 10) -> Dict:
        """
        Get statistics about senders.

        Args:
            top_n: Number of top senders to return

        Returns:
            Dictionary with sender statistics
        """
        senders = [e.sender for e in self.emails if e.sender]
        sender_counts = Counter(senders)

        return {
            'unique_senders': len(sender_counts),
            'top_senders': [
                {'sender': sender, 'count': count}
                for sender, count in sender_counts.most_common(top_n)
            ]
        }

    def get_temporal_statistics(self) -> Dict:
        """
        Get time-based statistics.

        Returns:
            Dictionary with temporal statistics
        """
        emails_with_dates = [e for e in self.emails if e.date]

        if not emails_with_dates:
            return {'error': 'No emails with date information'}

        # Group by year
        by_year = defaultdict(int)
        by_month = defaultdict(int)
        by_weekday = defaultdict(int)
        by_hour = defaultdict(int)

        weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

        for email in emails_with_dates:
            by_year[email.date.year] += 1
            by_month[email.date.strftime('%Y-%m')] += 1
            by_weekday[weekday_names[email.date.weekday()]] += 1
            by_hour[email.date.hour] += 1

        return {
            'emails_by_year': dict(sorted(by_year.items())),
            'emails_by_month': dict(sorted(by_month.items())),
            'emails_by_weekday': dict(by_weekday),
            'emails_by_hour': dict(sorted(by_hour.items())),
            'busiest_day': max(by_weekday.items(), key=lambda x: x[1]) if by_weekday else None,
            'busiest_hour': max(by_hour.items(), key=lambda x: x[1]) if by_hour else None
        }

    def get_attachment_statistics(self) -> Dict:
        """
        Get statistics about attachments.

        Returns:
            Dictionary with attachment statistics
        """
        all_attachments = []
        for email in self.emails:
            all_attachments.extend(email.attachments)

        if not all_attachments:
            return {'total_attachments': 0, 'message': 'No attachments found'}

        # Count file extensions
        extensions = []
        for filename in all_attachments:
            if '.' in filename:
                ext = filename.rsplit('.', 1)[1].lower()
                extensions.append(ext)

        ext_counts = Counter(extensions)

        return {
            'total_attachments': len(all_attachments),
            'unique_filenames': len(set(all_attachments)),
            'emails_with_attachments': len([e for e in self.emails if e.attachments]),
            'file_types': dict(ext_counts.most_common(10)),
            'avg_attachments_per_email': len(all_attachments) / len(self.emails)
        }

    def get_communication_patterns(self) -> Dict:
        """
        Analyze communication patterns.

        Returns:
            Dictionary with communication patterns
        """
        sender_recipient_pairs = defaultdict(int)

        for email in self.emails:
            if email.sender and email.recipient:
                # Normalize sender and recipient
                sender = email.sender.lower().strip()
                recipient = email.recipient.lower().strip()
                pair = tuple(sorted([sender, recipient]))
                sender_recipient_pairs[pair] += 1

        top_pairs = sorted(
            sender_recipient_pairs.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]

        return {
            'unique_communication_pairs': len(sender_recipient_pairs),
            'top_communication_pairs': [
                {
                    'participants': list(pair),
                    'email_count': count
                }
                for pair, count in top_pairs
            ]
        }

    def generate_report(self, output_file: str = None) -> str:
        """
        Generate a comprehensive text report.

        Args:
            output_file: Optional file path to save report

        Returns:
            Report as string
        """
        report_lines = []
        report_lines.append("=" * 70)
        report_lines.append("EMAIL ANALYSIS REPORT")
        report_lines.append("=" * 70)
        report_lines.append("")

        # Summary
        summary = self.get_summary()
        report_lines.append("SUMMARY")
        report_lines.append("-" * 70)
        report_lines.append(f"Total Emails: {summary['total_emails']}")
        report_lines.append(f"Emails with Dates: {summary['emails_with_dates']}")
        report_lines.append(f"Emails with Attachments: {summary['emails_with_attachments']}")
        report_lines.append(f"Total Attachments: {summary['total_attachments']}")
        report_lines.append(f"Total Size: {summary['total_size_readable']}")

        if 'earliest_email' in summary:
            report_lines.append(f"Date Range: {summary['earliest_email']} to {summary['latest_email']}")

        report_lines.append("")

        # Sender statistics
        sender_stats = self.get_sender_statistics()
        report_lines.append("TOP SENDERS")
        report_lines.append("-" * 70)
        report_lines.append(f"Unique Senders: {sender_stats['unique_senders']}")
        report_lines.append("")

        for i, sender_info in enumerate(sender_stats['top_senders'], 1):
            report_lines.append(f"{i:2d}. {sender_info['sender']:<50} {sender_info['count']:>5} emails")

        report_lines.append("")

        # Temporal statistics
        temporal = self.get_temporal_statistics()
        if 'error' not in temporal:
            report_lines.append("TEMPORAL PATTERNS")
            report_lines.append("-" * 70)

            if temporal.get('busiest_day'):
                report_lines.append(f"Busiest Day: {temporal['busiest_day'][0]} ({temporal['busiest_day'][1]} emails)")

            if temporal.get('busiest_hour'):
                report_lines.append(f"Busiest Hour: {temporal['busiest_hour'][0]}:00 ({temporal['busiest_hour'][1]} emails)")

            report_lines.append("")

        # Attachment statistics
        attachment_stats = self.get_attachment_statistics()
        if attachment_stats['total_attachments'] > 0:
            report_lines.append("ATTACHMENTS")
            report_lines.append("-" * 70)
            report_lines.append(f"Total Attachments: {attachment_stats['total_attachments']}")
            report_lines.append(f"Emails with Attachments: {attachment_stats['emails_with_attachments']}")
            report_lines.append(f"Average per Email: {attachment_stats['avg_attachments_per_email']:.2f}")
            report_lines.append("")
            report_lines.append("Top File Types:")
            for ext, count in list(attachment_stats['file_types'].items())[:10]:
                report_lines.append(f"  .{ext:<10} {count:>5} files")

            report_lines.append("")

        report_lines.append("=" * 70)

        report_text = "\n".join(report_lines)

        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report_text)

        return report_text

    def export_to_json(self, output_file: str):
        """
        Export all statistics to JSON file.

        Args:
            output_file: Path to output JSON file
        """
        data = {
            'summary': self.get_summary(),
            'sender_statistics': self.get_sender_statistics(top_n=20),
            'temporal_statistics': self.get_temporal_statistics(),
            'attachment_statistics': self.get_attachment_statistics(),
            'communication_patterns': self.get_communication_patterns()
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _format_bytes(self, bytes_size: int) -> str:
        """Format bytes into human-readable string."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
