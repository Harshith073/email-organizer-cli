# Email Organizer CLI

A powerful command-line utility for organizing and analyzing local email files stored in `.eml` or `.msg` format. Perfect for professionals and developers who need to manage offline email archives efficiently without using online clients or APIs.

## Features

- **Email Parsing**: Parse `.eml` and `.msg` email files
- **Metadata Extraction**: Extract subject, sender, recipient, date, and attachment details
- **Smart Organization**: Categorize emails by sender, date, topic, or attachments
- **Duplicate Detection**: Find and remove duplicate emails to save storage space
- **Keyword Filtering**: Search and filter emails by keywords in subject or body
- **Statistical Analysis**: Generate comprehensive reports about communication patterns
- **Export Reports**: Export statistics in text or JSON format

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Setup

1. Clone or download this repository:
```bash
git clone <repository-url>
cd email-organizer-cli
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Make the script executable (optional, Linux/Mac):
```bash
chmod +x organize_emails.py
```

## Usage

The tool provides several commands for different operations:

### 1. Analyze Emails

Scan and display information about email files in a directory:

```bash
python organize_emails.py analyze /path/to/emails
```

### 2. Organize Emails

Organize emails into folders based on different criteria:

#### By Sender
```bash
python organize_emails.py organize /path/to/emails --by sender --output organized_emails
```

#### By Date
```bash
python organize_emails.py organize /path/to/emails --by date --output organized_by_date
```

#### By Attachments
```bash
python organize_emails.py organize /path/to/emails --by attachments
```

#### By Topic (with keywords)
```bash
python organize_emails.py organize /path/to/emails --by topic \
  --keywords "work:meeting,project,deadline" "personal:family,vacation"
```

### 3. Find Duplicates

Detect and optionally remove duplicate emails:

#### Find duplicates (dry run)
```bash
python organize_emails.py duplicates /path/to/emails
```

#### Remove duplicates (keep first occurrence)
```bash
python organize_emails.py duplicates /path/to/emails --remove --dry-run=false --keep first
```

Options for `--keep`:
- `first`: Keep the first occurrence
- `last`: Keep the last occurrence
- `largest`: Keep the largest file

### 4. Filter Emails

Filter emails by keywords or sender:

#### Filter by keywords
```bash
python organize_emails.py filter /path/to/emails --keywords "invoice" "receipt" "payment"
```

#### Filter by keywords (search in body too)
```bash
python organize_emails.py filter /path/to/emails --keywords "urgent" --search-body
```

#### Filter by sender
```bash
python organize_emails.py filter /path/to/emails --sender "john@example.com" "jane@company.com"
```

#### Save filtered emails to a folder
```bash
python organize_emails.py filter /path/to/emails --keywords "invoice" --output filtered_invoices
```

### 5. Generate Statistics

Create comprehensive reports about your email archive:

#### Text report (console output)
```bash
python organize_emails.py stats /path/to/emails
```

#### Save text report to file
```bash
python organize_emails.py stats /path/to/emails --output report.txt
```

#### Export to JSON
```bash
python organize_emails.py stats /path/to/emails --format json --output stats.json
```

## Statistics Included

The statistics report includes:

- **Summary**: Total emails, date range, total size
- **Top Senders**: Most frequent email correspondents
- **Temporal Patterns**: Emails by year, month, weekday, hour
- **Attachment Statistics**: File types, counts, averages
- **Communication Patterns**: Most frequent communication pairs

## File Structure

```
email-organizer-cli/
├── email_organizer/
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # Command-line interface
│   ├── parser.py            # Email parsing (.eml and .msg)
│   ├── organizer.py         # Email organization and filtering
│   ├── duplicates.py        # Duplicate detection
│   └── statistics.py        # Statistics and reporting
├── examples/
│   └── sample_emails/       # Sample email files (for testing)
├── tests/                   # Unit tests
├── organize_emails.py       # Main entry script
├── requirements.txt         # Python dependencies
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## Advanced Usage

### Using as a Python Module

You can also use the organizer as a Python module:

```python
from email_organizer.parser import EmailParser
from email_organizer.organizer import EmailOrganizer
from email_organizer.statistics import EmailStatistics

# Parse emails
parser = EmailParser()
email = parser.parse_file('path/to/email.eml')

# Organize emails
organizer = EmailOrganizer()
organizer.add_email(email)
organized = organizer.organize_by_sender()

# Generate statistics
stats = EmailStatistics([email])
report = stats.generate_report()
print(report)
```

### Custom Topic Organization

Create custom topic categories with specific keywords:

```python
from email_organizer.organizer import EmailOrganizer

organizer = EmailOrganizer()
# ... add emails ...

keywords = {
    'Finance': ['invoice', 'payment', 'receipt', 'billing'],
    'HR': ['hiring', 'interview', 'onboarding', 'benefits'],
    'Support': ['ticket', 'issue', 'bug', 'help'],
    'Marketing': ['campaign', 'newsletter', 'promotion']
}

organized = organizer.organize_by_topic(keywords)
```

## Examples

### Example 1: Monthly Email Cleanup

```bash
# 1. Analyze your emails
python organize_emails.py analyze ~/Downloads/old_emails

# 2. Find and view duplicates
python organize_emails.py duplicates ~/Downloads/old_emails

# 3. Remove duplicates
python organize_emails.py duplicates ~/Downloads/old_emails --remove --dry-run=false

# 4. Organize by date
python organize_emails.py organize ~/Downloads/old_emails --by date --output ~/organized_by_month

# 5. Generate statistics
python organize_emails.py stats ~/Downloads/old_emails --output email_report.txt
```

### Example 2: Find Important Emails

```bash
# Find all emails with "invoice" or "receipt"
python organize_emails.py filter ~/emails --keywords "invoice" "receipt" --output invoices_folder

# Find all emails from your manager
python organize_emails.py filter ~/emails --sender "manager@company.com" --output manager_emails
```

### Example 3: Audit Communications

```bash
# Generate detailed statistics in JSON format
python organize_emails.py stats ~/emails --format json --output audit.json

# The JSON file will contain:
# - Communication patterns
# - Email frequency by time
# - Top senders and recipients
# - Attachment statistics
```

## Supported Email Formats

- **`.eml`**: Standard email format (RFC 822), used by most email clients
- **`.msg`**: Microsoft Outlook email format

## Technical Details

### Built With

- **Python standard library**:
  - `email`: Email parsing and MIME handling
  - `os`: File system operations
  - `argparse`: Command-line interface
  - `hashlib`: Duplicate detection
  - `collections`: Data structures for analysis

- **External dependencies**:
  - `extract-msg`: For parsing Outlook `.msg` files
  - `python-dateutil`: Advanced date parsing

### Duplicate Detection

Duplicates are detected using MD5 hash of:
- Email subject
- Sender
- First 5000 characters of body

This ensures that emails with identical content are identified even if stored in different files.

## Troubleshooting

### Issue: "extract-msg library not installed"

**Solution**: Install the missing dependency:
```bash
pip install extract-msg
```

### Issue: Permission denied when removing duplicates

**Solution**: Check file permissions or run with appropriate privileges:
```bash
# Linux/Mac
sudo python organize_emails.py duplicates /path/to/emails --remove

# Or change permissions
chmod 644 /path/to/emails/*.eml
```

### Issue: Encoding errors when parsing emails

The parser handles encoding errors gracefully. If you see warnings about encoding, the tool will still extract what it can from the email.

## Performance

- **Speed**: Processes approximately 100-500 emails per second (depends on file size and storage speed)
- **Memory**: Uses minimal memory by processing emails one at a time
- **Storage**: Organizing emails creates copies; ensure sufficient disk space

## Contributing

Contributions are welcome! Areas for improvement:

- Support for additional email formats
- Advanced filtering options (date ranges, size filters)
- Email thread detection
- GUI interface
- Cloud storage integration

## License

This project is provided as-is for educational and professional use.

## Author

Email Organizer CLI

## Acknowledgments

- Built with Python's powerful `email` module
- Uses `extract-msg` library for Outlook support
- Demonstrates text processing and automation best practices

---

**Note**: This tool works entirely offline with local files. No email credentials or internet connection required.
