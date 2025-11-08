# Quick Start Guide

Get started with Email Organizer CLI in 5 minutes!

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Try it Now with Sample Emails

We've included sample emails in the `examples/sample_emails` directory. Try these commands:

### 1. Analyze Emails
```bash
python organize_emails.py analyze examples/sample_emails
```

### 2. Find Duplicates
```bash
python organize_emails.py duplicates examples/sample_emails
```

### 3. Generate Statistics
```bash
python organize_emails.py stats examples/sample_emails
```

### 4. Filter by Keywords
```bash
python organize_emails.py filter examples/sample_emails --keywords "invoice"
```

### 5. Organize by Sender
```bash
python organize_emails.py organize examples/sample_emails --by sender
```

## Use with Your Emails

Replace `examples/sample_emails` with the path to your email directory:

```bash
# Analyze your emails
python organize_emails.py analyze /path/to/your/emails

# Organize them
python organize_emails.py organize /path/to/your/emails --by sender --output my_organized_emails
```

## Common Commands

| Task | Command |
|------|---------|
| Analyze emails | `python organize_emails.py analyze <directory>` |
| Organize by sender | `python organize_emails.py organize <directory> --by sender` |
| Organize by date | `python organize_emails.py organize <directory> --by date` |
| Find duplicates | `python organize_emails.py duplicates <directory>` |
| Filter emails | `python organize_emails.py filter <directory> --keywords "word1" "word2"` |
| Generate report | `python organize_emails.py stats <directory> --output report.txt` |

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore the [examples](examples/) directory
- Check available options with `python organize_emails.py --help`

## Need Help?

```bash
# Get help for any command
python organize_emails.py <command> --help

# Examples:
python organize_emails.py organize --help
python organize_emails.py filter --help
```

Happy organizing!
