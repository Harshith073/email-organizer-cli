"""
Main CLI interface for the email organizer.
"""

import os
import sys
import argparse
from typing import List
from datetime import datetime

from .parser import EmailParser
from .organizer import EmailOrganizer
from .duplicates import DuplicateDetector
from .statistics import EmailStatistics


def scan_directory(directory: str, extensions: List[str] = ['.eml', '.msg']) -> List[str]:
    """
    Recursively scan directory for email files.

    Args:
        directory: Directory to scan
        extensions: List of file extensions to look for

    Returns:
        List of email file paths
    """
    email_files = []

    for root, dirs, files in os.walk(directory):
        for file in files:
            if any(file.lower().endswith(ext) for ext in extensions):
                email_files.append(os.path.join(root, file))

    return email_files


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Email Organizer CLI - Organize and analyze local email files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Analyze emails in a directory
  python -m email_organizer.cli analyze /path/to/emails

  # Organize emails by sender
  python -m email_organizer.cli organize /path/to/emails --by sender

  # Find duplicates
  python -m email_organizer.cli duplicates /path/to/emails

  # Filter emails by keyword
  python -m email_organizer.cli filter /path/to/emails --keywords "invoice" "receipt"

  # Generate statistics report
  python -m email_organizer.cli stats /path/to/emails --output report.txt
        '''
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze email files')
    analyze_parser.add_argument('directory', help='Directory containing email files')
    analyze_parser.add_argument('--recursive', '-r', action='store_true',
                               help='Scan directory recursively (default: True)')

    # Organize command
    organize_parser = subparsers.add_parser('organize', help='Organize emails into folders')
    organize_parser.add_argument('directory', help='Directory containing email files')
    organize_parser.add_argument('--by', choices=['sender', 'date', 'topic', 'attachments'],
                                default='sender', help='Organize by criteria (default: sender)')
    organize_parser.add_argument('--output', '-o', default='organized_emails',
                                help='Output directory (default: organized_emails)')
    organize_parser.add_argument('--keywords', nargs='+',
                                help='Keywords for topic-based organization (format: topic:keyword1,keyword2)')

    # Duplicates command
    duplicates_parser = subparsers.add_parser('duplicates', help='Find and remove duplicate emails')
    duplicates_parser.add_argument('directory', help='Directory containing email files')
    duplicates_parser.add_argument('--remove', action='store_true',
                                  help='Remove duplicates (keeps first occurrence)')
    duplicates_parser.add_argument('--keep', choices=['first', 'last', 'largest'],
                                  default='first', help='Which duplicate to keep (default: first)')
    duplicates_parser.add_argument('--dry-run', action='store_true', default=True,
                                  help='Dry run - show what would be deleted without deleting')

    # Filter command
    filter_parser = subparsers.add_parser('filter', help='Filter emails by criteria')
    filter_parser.add_argument('directory', help='Directory containing email files')
    filter_parser.add_argument('--keywords', '-k', nargs='+', help='Filter by keywords')
    filter_parser.add_argument('--sender', '-s', nargs='+', help='Filter by sender')
    filter_parser.add_argument('--search-body', action='store_true',
                              help='Also search in email body')
    filter_parser.add_argument('--output', '-o', help='Output directory for filtered emails')

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Generate statistics and reports')
    stats_parser.add_argument('directory', help='Directory containing email files')
    stats_parser.add_argument('--output', '-o', help='Output file for report')
    stats_parser.add_argument('--format', choices=['text', 'json'], default='text',
                            help='Report format (default: text)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Execute command
    if args.command == 'analyze':
        cmd_analyze(args)
    elif args.command == 'organize':
        cmd_organize(args)
    elif args.command == 'duplicates':
        cmd_duplicates(args)
    elif args.command == 'filter':
        cmd_filter(args)
    elif args.command == 'stats':
        cmd_stats(args)


def cmd_analyze(args):
    """Analyze email files."""
    print(f"Scanning directory: {args.directory}")

    email_files = scan_directory(args.directory)
    print(f"Found {len(email_files)} email files")

    if not email_files:
        print("No email files found!")
        return

    print("\nParsing emails...")
    email_parser = EmailParser()
    emails = []

    for i, filepath in enumerate(email_files, 1):
        print(f"  [{i}/{len(email_files)}] {os.path.basename(filepath)}", end='\r')
        email = email_parser.parse_file(filepath)
        if email:
            emails.append(email)

    print(f"\nSuccessfully parsed {len(emails)} emails")

    # Show sample
    print("\n--- Sample Emails ---")
    for i, email in enumerate(emails[:5], 1):
        print(f"\n{i}. {email.filename}")
        print(f"   From: {email.sender}")
        print(f"   Subject: {email.subject}")
        print(f"   Date: {email.date}")
        print(f"   Attachments: {len(email.attachments)}")


def cmd_organize(args):
    """Organize emails into folders."""
    print(f"Scanning directory: {args.directory}")

    email_files = scan_directory(args.directory)
    print(f"Found {len(email_files)} email files")

    if not email_files:
        print("No email files found!")
        return

    print("\nParsing emails...")
    email_parser = EmailParser()
    organizer = EmailOrganizer(args.output)

    for i, filepath in enumerate(email_files, 1):
        print(f"  [{i}/{len(email_files)}] {os.path.basename(filepath)}", end='\r')
        email = email_parser.parse_file(filepath)
        if email:
            organizer.add_email(email)

    print(f"\nParsed {len(organizer.emails)} emails")

    print(f"\nOrganizing by {args.by}...")

    if args.by == 'sender':
        organized = organizer.organize_by_sender(copy_files=True)
    elif args.by == 'date':
        organized = organizer.organize_by_date(copy_files=True)
    elif args.by == 'attachments':
        organized = organizer.organize_by_has_attachments(copy_files=True)
    elif args.by == 'topic':
        # Parse keywords
        keywords = {}
        if args.keywords:
            for kw in args.keywords:
                if ':' in kw:
                    topic, words = kw.split(':', 1)
                    keywords[topic] = [w.strip() for w in words.split(',')]
        else:
            print("No keywords provided for topic organization!")
            return
        organized = organizer.organize_by_topic(keywords, copy_files=True)

    print(f"\nEmails organized into {len(organized)} categories:")
    for category, emails in organized.items():
        print(f"  {category}: {len(emails)} emails")

    print(f"\nOrganized emails saved to: {args.output}")


def cmd_duplicates(args):
    """Find and optionally remove duplicate emails."""
    print(f"Scanning directory: {args.directory}")

    email_files = scan_directory(args.directory)
    print(f"Found {len(email_files)} email files")

    if not email_files:
        print("No email files found!")
        return

    print("\nParsing emails...")
    email_parser = EmailParser()
    detector = DuplicateDetector()

    for i, filepath in enumerate(email_files, 1):
        print(f"  [{i}/{len(email_files)}] {os.path.basename(filepath)}", end='\r')
        email = email_parser.parse_file(filepath)
        if email:
            detector.add_email(email)

    print(f"\nParsed {len(detector.emails)} emails")

    print("\nDetecting duplicates...")
    duplicates = detector.detect_by_content_hash()

    if not duplicates:
        print("No duplicates found!")
        return

    stats = detector.get_duplicate_statistics()
    print(f"\nDuplicate Statistics:")
    print(f"  Total Emails: {stats['total_emails']}")
    print(f"  Unique Emails: {stats['unique_emails']}")
    print(f"  Duplicate Groups: {stats['duplicate_groups']}")
    print(f"  Total Duplicates: {stats['total_duplicates']}")
    print(f"  Space Wasted: {detector.format_wasted_space(stats['space_wasted'])}")

    print("\n--- Duplicate Groups ---")
    for i, (hash_key, emails) in enumerate(list(duplicates.items())[:10], 1):
        print(f"\nGroup {i}: {len(emails)} duplicates")
        for email in emails:
            print(f"  - {email.filepath}")

    if args.remove:
        print(f"\nRemoving duplicates (keeping {args.keep})...")
        count, removed = detector.remove_duplicates(keep=args.keep, dry_run=args.dry_run)

        if args.dry_run:
            print(f"DRY RUN: Would remove {count} files")
        else:
            print(f"Removed {count} duplicate files")


def cmd_filter(args):
    """Filter emails by criteria."""
    print(f"Scanning directory: {args.directory}")

    email_files = scan_directory(args.directory)
    print(f"Found {len(email_files)} email files")

    if not email_files:
        print("No email files found!")
        return

    print("\nParsing emails...")
    email_parser = EmailParser()
    organizer = EmailOrganizer()

    for i, filepath in enumerate(email_files, 1):
        print(f"  [{i}/{len(email_files)}] {os.path.basename(filepath)}", end='\r')
        email = email_parser.parse_file(filepath)
        if email:
            organizer.add_email(email)

    print(f"\nParsed {len(organizer.emails)} emails")

    filtered_emails = organizer.emails

    if args.keywords:
        print(f"\nFiltering by keywords: {args.keywords}")
        filtered_emails = organizer.filter_by_keywords(args.keywords, args.search_body)

    if args.sender:
        print(f"\nFiltering by sender: {args.sender}")
        organizer.emails = filtered_emails
        filtered_emails = organizer.filter_by_sender(args.sender)

    print(f"\nFound {len(filtered_emails)} matching emails:")
    for i, email in enumerate(filtered_emails[:20], 1):
        print(f"{i:3d}. {email.sender or 'Unknown':<40} | {email.subject or 'No Subject'}")

    if len(filtered_emails) > 20:
        print(f"... and {len(filtered_emails) - 20} more")

    if args.output:
        print(f"\nCopying filtered emails to: {args.output}")
        os.makedirs(args.output, exist_ok=True)
        for email in filtered_emails:
            import shutil
            dest = os.path.join(args.output, email.filename)
            shutil.copy2(email.filepath, dest)
        print(f"Copied {len(filtered_emails)} emails")


def cmd_stats(args):
    """Generate statistics and reports."""
    print(f"Scanning directory: {args.directory}")

    email_files = scan_directory(args.directory)
    print(f"Found {len(email_files)} email files")

    if not email_files:
        print("No email files found!")
        return

    print("\nParsing emails...")
    email_parser = EmailParser()
    emails = []

    for i, filepath in enumerate(email_files, 1):
        print(f"  [{i}/{len(email_files)}] {os.path.basename(filepath)}", end='\r')
        email = email_parser.parse_file(filepath)
        if email:
            emails.append(email)

    print(f"\nParsed {len(emails)} emails")

    print("\nGenerating statistics...")
    stats = EmailStatistics(emails)

    if args.format == 'json':
        output_file = args.output or 'email_stats.json'
        stats.export_to_json(output_file)
        print(f"\nStatistics exported to: {output_file}")
    else:
        report = stats.generate_report(args.output)
        print("\n" + report)
        if args.output:
            print(f"\nReport saved to: {args.output}")


if __name__ == '__main__':
    main()
